"""Read the Pico RC telemetry from the Pi's USB serial port."""
import glob
import json
import os
from pathlib import Path
import time

import serial


def run():
    output = Path(os.environ["XDG_RUNTIME_DIR"]) / "lux-drive" / "latest.json"
    temporary = output.with_suffix(".tmp")
    while True:
        try:
            port = next(iter(glob.glob("/dev/serial/by-id/usb-MicroPython_Board*")), None)
            if port:
                with serial.Serial(port, 115200, timeout=0.25, exclusive=True) as usb:
                    pending = b""
                    while True:
                        pending += usb.read(min(usb.in_waiting or 1, 4096))
                        lines = pending.split(b"\n")
                        pending = lines.pop()[-1024:]
                        for line in reversed(lines):
                            if line.startswith(b"LUXRC1 "):
                                try:
                                    sample = json.loads(line[7:])
                                except ValueError:
                                    continue
                                if not isinstance(sample, dict):
                                    continue
                                wheels = sample.get("wheels")
                                if not isinstance(wheels, list) or len(wheels) != 4:
                                    continue
                                if any(type(w) is not int or abs(w) > 100 for w in wheels):
                                    continue
                                sample["timestamp"] = time.time_ns() // 1_000_000
                                temporary.write_text(json.dumps(sample))
                                temporary.replace(output)
                                break
        except (OSError, serial.SerialException):
            pass
        output.unlink(missing_ok=True)
        time.sleep(1)


if __name__ == "__main__":
    run()
