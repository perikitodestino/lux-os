"""Run the stepper test in Pico RAM and reset to the installed firmware."""
import argparse
from pathlib import Path
import sys
import time

import serial

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "pico"))
from deploy_pico import raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port")
    args = parser.parse_args()
    source = Path(__file__).with_name("turn_once.py").read_text(encoding="ascii")

    with serial.Serial(args.port, 115200, timeout=3, write_timeout=3, exclusive=True) as dev:
        try:
            dev.write(b"\x03\x03")
            time.sleep(0.25)
            dev.reset_input_buffer()
            dev.write(b"\x01")
            if b"raw REPL" not in dev.read_until(b">"):
                raise RuntimeError("The Pico did not enter raw REPL.")
            dev.timeout = 22
            result = raw(dev, source)
            if result != "STEPPER_DONE 4096":
                raise RuntimeError(f"Unexpected result: {result!r}")
            print(result)
        finally:
            dev.write(b"\x03\x03")
            time.sleep(0.25)
            dev.reset_input_buffer()
            dev.write(b"\x02\r\x04")


if __name__ == "__main__":
    main()
