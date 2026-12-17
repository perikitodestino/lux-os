"""Prefer paired USB, otherwise fetch signed samples from the WH."""
import contextlib
import json
import os
from pathlib import Path
import runpy
import time
import tomllib

import serial


def configured_port():
    config = Path.home() / ".config/lux-os/config.toml"
    settings = tomllib.loads(config.read_text(encoding="utf-8"))
    port = settings.get("movement", {}).get("port")
    if port is None:
        port = settings.get("modules", {}).get("conversation", {}).get("pico_port")
    if not port or Path(port).parent != Path("/dev/serial/by-id"):
        raise ValueError("Configure movement.port with the verified robot USB by-id path")
    return port


def publish(output, sample, transport):
    if not isinstance(sample, dict):
        return
    wheels = sample.get("wheels")
    if not isinstance(wheels, list) or len(wheels) != 4:
        return
    if any(type(w) is not int or abs(w) > 100 for w in wheels):
        return
    sample["timestamp"] = time.time_ns() // 1_000_000
    sample["transport"] = transport
    temporary = output.with_suffix(".tmp")
    temporary.write_text(json.dumps(sample))
    temporary.replace(output)


def pending_limit(output):
    path = output.with_name("limit.json")
    try:
        change = json.loads(path.read_text())
    except FileNotFoundError:
        return
    value = change["limit"]
    if type(value) is int and 0 <= value <= 100 and 0 <= time.time()*1000 - change["at"] < 1600:
        return value


def read_usb(port, output):
    with serial.Serial(port, 115200, timeout=0.25, write_timeout=0.2, exclusive=True) as usb:
        while True:
            line = usb.readline(1024)
            if not line.startswith(b"LUXRC1 "):
                continue
            try:
                sample = json.loads(line[7:])
            except ValueError:
                continue
            publish(output, sample, "USB")
            value = pending_limit(output)
            if value is not None and isinstance(sample, dict) and sample.get("limit") != value:
                usb.write(f"LIMIT {value}\n".encode())


def read_wifi(port, output):
    client = runpy.run_path(str(Path.home() / ".local/bin/lux-pico.py"))
    config = json.loads(client["CONFIG"].read_text())
    network = client["Network"](config)
    with contextlib.closing(network.sock):
        expected = config["uid"] + " Raspberry Pi Pico W with RP2040"
        if network.send("info", attempts=4) != expected:
            raise ValueError("Unexpected board")
        while not Path(port).exists():
            network.ticket = "?"
            sample = json.loads(network.send("sample", attempts=2))
            publish(output, sample, "Wi-Fi")
            value = pending_limit(output)
            if value is not None and sample.get("limit") != value:
                network.send(f"limit {value}", attempts=1)
            time.sleep(0.06)


def run():
    port = configured_port()
    output = Path(os.environ["XDG_RUNTIME_DIR"]) / "lux-drive" / "latest.json"
    while True:
        try:
            if Path(port).exists():
                read_usb(port, output)
            else:
                read_wifi(port, output)
        except (OSError, RuntimeError, ValueError, serial.SerialException) as error:
            print("Drive link:", error)
            output.unlink(missing_ok=True)
            time.sleep(1)


if __name__ == "__main__":
    run()
