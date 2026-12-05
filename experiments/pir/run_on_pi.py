"""Run read_pir.py in the Pico's RAM over USB."""
import argparse
from pathlib import Path
import sys
import time

import serial

sys.path.insert(0, str(Path.home() / ".local/share/lux-os/pico"))
from deploy_pico import raw

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("port")
args = parser.parse_args()
source = Path(__file__).with_name("read_pir.py").read_text(encoding="ascii")

with serial.Serial(args.port, 115200, timeout=3, write_timeout=3, exclusive=True) as dev:
    dev.write(b"\x03\x03")
    try:
        time.sleep(0.25)
        dev.reset_input_buffer()
        dev.write(b"\x01")
        if b"raw REPL" not in dev.read_until(b">"):
            raise RuntimeError("The Pico did not enter raw REPL.")
        print("PIR test started (60 seconds).", flush=True)
        dev.timeout = 65
        print(raw(dev, source), flush=True)
    finally:
        dev.write(b"\x03\x03")
        time.sleep(0.25)
        dev.reset_input_buffer()
        dev.write(b"\x02\r\x04")
