"""Install the Lux Pico modules over USB, with verified backups and staging."""
import argparse
import ast
from datetime import datetime
import hashlib
import json
import sys
from pathlib import Path
import time

import serial
from serial.tools import list_ports

ROOT = Path(__file__).resolve().parents[2] / "luxos" / "pico"
MODULES = ("drive.py", "gamepad.py", "wheel_output.py", "transfer.py", "boot.py", "main.py")


def raw(dev, command):
    dev.write(command.encode() + b"\x04")
    response = dev.read_until(b"\x04")
    errors = dev.read_until(b"\x04")
    prompt = dev.read_until(b">")
    if not response.startswith(b"OK") or not response.endswith(b"\x04") or errors != b"\x04" or not prompt.endswith(b">"):
        raise RuntimeError(f"MicroPython: {response[:180]!r} {errors[:180]!r}")
    return response[2:-1].decode().strip()


def checksum(dev, name):
    return raw(dev, f"print(ubinascii.hexlify(hashlib.sha256(open({name!r},'rb').read()).digest()).decode())")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port")
    parser.add_argument("--restore", type=Path)
    args = parser.parse_args()
    sources = {"main.py": args.restore.read_bytes()} if args.restore else {
        name: (ROOT / name).read_bytes() for name in MODULES
    }
    home = Path.home()
    config = home / (".config/lux-os/pico-link.json" if sys.platform == "win32" else "Lux/config/secrets/pico-link.json")
    uid = json.loads(config.read_text())["uid"]
    if not uid or not any(p.device == args.port and (p.serial_number or "").lower() == uid
                          for p in list_ports.comports()):
        raise RuntimeError("Puerto distinto de la Pico 2 W emparejada")
    with serial.Serial(args.port, 115200, timeout=3, write_timeout=3, exclusive=True) as dev:
        dev.write(b"\x03\x03")
        time.sleep(0.25)
        dev.reset_input_buffer()
        dev.write(b"\x01")
        if b"raw REPL" not in dev.read_until(b">"):
            raise RuntimeError("No respondió el REPL de MicroPython.")
        try:
            board = raw(dev, "import os, machine; print(os.uname().machine, machine.unique_id().hex())")
            if board != "Raspberry Pi Pico 2 W with RP2350 " + uid:
                raise RuntimeError(f"Se esperaba la Pico 2 W de Lux con RP2350")
            names = ast.literal_eval(raw(dev, "import os, ubinascii, hashlib; print(os.listdir('/'))"))
            backup = (ROOT.parents[1] if sys.platform == "win32" else Path.home() / "Lux")
            backup = backup / "backups/pico/pico2w" / datetime.now().strftime("pico-%Y%m%d-%H%M%S-%f")
            backup.mkdir(parents=True)
            for name in sources:
                if name in names:
                    (backup / name).write_bytes(ast.literal_eval(raw(dev, f"print(open({name!r},'rb').read())")))
            hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in backup.iterdir()}
            (backup / "backup.json").write_text(json.dumps(hashes))
            print(f"Copia del firmware anterior: {backup}", flush=True)

            for name, source in sources.items():
                stage = name + ".stage"
                raw(dev, f"open({stage!r},'wb').close()")
                for start in range(0, len(source), 240):
                    raw(dev, f"with open({stage!r},'ab') as f:\n f.write({source[start:start+240]!r})")
                if checksum(dev, stage) != hashlib.sha256(source).hexdigest():
                    raise RuntimeError(f"Verificación fallida: {stage}")
            for name, source in sources.items():
                raw(dev, f"os.rename({name + '.stage'!r},{name!r})")
                if checksum(dev, name) != hashlib.sha256(source).hexdigest():
                    raise RuntimeError(f"Verificación fallida: {name}")
                print(f"{name} instalado y verificado.", flush=True)
        finally:
            dev.write(b"\x02\r\x04")


if __name__ == "__main__":
    main()
