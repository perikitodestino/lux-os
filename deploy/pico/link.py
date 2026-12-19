"""Manage the paired Pico 2 W from Windows or Linux, preferring local USB."""
import argparse
import contextlib
import hashlib
import hmac
import json
import secrets
import socket
import subprocess
import sys
import time
from pathlib import Path

import serial
from serial.tools import list_ports

CONFIG = (Path.home() / ".config" / "lux-os" / "pico-link.json" if sys.platform == "win32"
          else Path.home() / "Lux/config/secrets/pico-link.json")


class Network:
    def __init__(self, config):
        self.key = bytes.fromhex(config["key"])
        self.host = config["host"]
        self.ticket = "?"
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        self.sock.settimeout(0.65)

    def send(self, request, attempts=None):
        nonce = secrets.token_hex(12)
        body = f"{nonce}|{self.ticket}|{request}".encode()
        packet = hmac.digest(self.key, body, "sha256") + body
        discovering = self.ticket == "?"
        for attempt in range(attempts or (32 if discovering else 7)):
            broadcast = discovering and attempt % 4 == 3
            host = "255.255.255.255" if broadcast else self.host
            self.sock.sendto(packet, (host, 48320))
            deadline = time.monotonic() + 0.65
            while time.monotonic() < deadline:
                try:
                    reply, addr = self.sock.recvfrom(1024)
                except socket.timeout:
                    break
                data = reply[32:]
                if not hmac.compare_digest(reply[:32], hmac.digest(self.key, data, "sha256")):
                    continue
                echoed, ticket, result = data.decode().split("|", 2)
                if echoed != nonce or ticket == "?":
                    continue
                self.ticket = ticket
                self.host = addr[0]
                if result.startswith("error "):
                    raise RuntimeError(result)
                return result
        raise TimeoutError("No signed response. Check power, network and current file hash before retrying.")


@contextlib.contextmanager
def usb(port):
    service = ["systemctl", "--user"]
    active = sys.platform.startswith("linux") and subprocess.run(
        service + ["is-active", "--quiet", "lux-drive"]).returncode == 0
    if active:
        subprocess.run(service + ["stop", "lux-drive"], check=True)
    try:
        with serial.Serial(port, 115200, timeout=4, write_timeout=3) as dev:
            def raw(code):
                dev.write(code.encode() + b"\x04")
                output = dev.read_until(b"\x04")
                error = dev.read_until(b"\x04")
                if dev.read_until(b">") != b">" or error != b"\x04" or not output.startswith(b"OK"):
                    raise RuntimeError(error[-180:])
                return output[2:-1].decode().strip()

            dev.write(b"\x03\x03")
            try:
                time.sleep(0.25)
                dev.reset_input_buffer()
                dev.write(b"\x01")
                if b"raw REPL" not in dev.read_until(b">"):
                    raise RuntimeError("USB REPL unavailable")
                raw("import transfer; transfer.session=None")
                def send(req):
                    if req == "execute":
                        return raw("transfer.execute_job()")
                    return raw("print(transfer.command(" + repr(req) + "))")
                yield send
            finally:
                dev.write(b"\x02\r\x04")
    finally:
        if active:
            subprocess.run(service + ["start", "lux-drive"], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["info", "put", "hash", "run", "restart"])
    parser.add_argument("file", nargs="?", type=Path)
    parser.add_argument("--wifi", action="store_true", help="Force network for diagnostics")
    args = parser.parse_args()
    if args.action in ("put", "hash", "run") and not args.file:
        parser.error("File required")
    config = json.loads(CONFIG.read_text())
    port = next((p.device for p in list_ports.comports()
                 if (p.serial_number or "").lower() == config["uid"]), None)
    with contextlib.ExitStack() as stack:
        wired = port and not args.wifi
        if wired:
            send = stack.enter_context(usb(port))
        else:
            network = Network(config)
            stack.callback(network.sock.close)
            send = network.send
        identity = send("info")
        if identity != config["uid"] + " Raspberry Pi Pico 2 W with RP2350":
            raise RuntimeError("Unexpected board")
        print("USB " + port if wired else "Wi-Fi " + network.host, "Pico 2 W RP2350 verified")
        if args.action == "info":
            return
        if args.action == "hash":
            print(send("hash " + args.file.name))
            return
        if args.action == "restart":
            if not wired:
                print(send("restart"))
            return
        data = args.file.read_bytes()
        expected = hashlib.sha256(data).hexdigest()
        name = "RAM" if args.action == "run" else args.file.name
        if send(f"begin {name} {len(data)} {expected}") != "ready":
            raise RuntimeError("Upload rejected")
        chunk = 96 if wired else 384
        for offset in range(0, len(data), chunk):
            block = data[offset:offset+chunk]
            if send(f"data {offset} {block.hex()}") != str(offset + len(block)):
                raise RuntimeError("Incomplete block")
        result = send("finish")
        if name == "RAM":
            if wired:
                print(send("execute"))
            else:
                print(result)
        elif result != expected or send("hash " + name) != expected:
            raise RuntimeError("Verification failed")
        else:
            print(name, "flash verified", expected)


if __name__ == "__main__":
    main()
