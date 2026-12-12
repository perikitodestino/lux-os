"""Install the button firmware over USB and preserve the previous main.py."""
import argparse
import ast
from datetime import datetime
import hashlib
from pathlib import Path
import time

import serial

ROOT = Path(__file__).resolve().parent


def raw(dev, command):
    dev.write(command.encode() + b"\x04")
    response = dev.read_until(b"\x04")
    errors = dev.read_until(b"\x04")
    prompt = dev.read_until(b">")
    if not response.startswith(b"OK") or not response.endswith(b"\x04") or errors != b"\x04" or not prompt.endswith(b">"):
        raise RuntimeError(f"MicroPython: {response[:180]!r} {errors[:180]!r}")
    return response[2:-1].decode().strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port")
    parser.add_argument("--restore", type=Path)
    args = parser.parse_args()
    source = (args.restore or ROOT / "pico_main.py").read_bytes()
    with serial.Serial(args.port, 115200, timeout=3, write_timeout=3) as dev:
        dev.write(b"\x03\x03")
        time.sleep(0.25)
        dev.reset_input_buffer()
        dev.write(b"\x01")
        if b"raw REPL" not in dev.read_until(b">"):
            raise RuntimeError("No respondió el REPL de MicroPython.")
        names = ast.literal_eval(raw(dev, "import os; print(os.listdir('/'))"))
        if "main.py" in names:
            previous = ast.literal_eval(raw(dev, "print(open('main.py','rb').read())"))
            backup_dir = Path.home() / ".local/share/lux-conversacion/backups"
            backup_dir.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
            backup = backup_dir / f"pico-main-{stamp}.py"
            with backup.open("xb") as file:
                file.write(previous)
            print(f"Copia del programa anterior: {backup}", flush=True)

        raw(dev, "open('lux-stage.py','wb').close()")
        for start in range(0, len(source), 240):
            raw(dev, f"with open('lux-stage.py','ab') as f:\n f.write({source[start:start+240]!r})")
        digest = hashlib.sha256(source).hexdigest()
        actual = raw(dev, "import ubinascii, hashlib; print(ubinascii.hexlify(hashlib.sha256(open('lux-stage.py','rb').read()).digest()).decode())")
        if digest != actual:
            raise RuntimeError("El archivo temporal no coincide con el original.")
        raw(dev, "os.rename('lux-stage.py','main.py')")
        if digest != raw(dev, "print(ubinascii.hexlify(hashlib.sha256(open('main.py','rb').read()).digest()).decode())"):
            raise RuntimeError("No se pudo verificar main.py.")
        print("main.py instalado y verificado.", flush=True)
        dev.write(b"import machine; machine.reset()\x04")


if __name__ == "__main__":
    main()
