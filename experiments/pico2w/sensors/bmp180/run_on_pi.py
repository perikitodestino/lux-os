"""Run the BMP180 bench test in Pico 2 W RAM and update the panel."""
import argparse
import json
import os
from pathlib import Path
import signal
import time

import serial


def decode(line):
    fields = line.strip().split()
    if len(fields) == 2 and fields[0] == b"BMP180" and fields[1] in (b"missing", b"calibration"):
        return {"state": fields[1].decode()}
    if len(fields) == 3 and fields[:2] == [b"BMP180", b"identity"]:
        return {"state": "identity"}
    if len(fields) == 4 and fields[:2] == [b"BMP180", b"sample"]:
        try:
            temperature, pressure = map(int, fields[2:])
        except ValueError:
            return None
        if -400 <= temperature <= 850 and 30_000 <= pressure <= 110_000:
            return {"state": "live", "temperature": temperature / 10, "pressure": pressure / 100}
        return {"state": "range"}
    return None


def collect(device, source, output):
    stage = output.with_suffix(".tmp")
    try:
        device.write(b"\x02\r\x03\x03")
        time.sleep(0.3)
        device.reset_input_buffer()
        device.write(b"\x01")
        if b"raw REPL" not in device.read_until(b">"):
            raise RuntimeError("The Pico did not enter raw REPL.")
        device.write(b"import os; print(os.uname().machine)\x04")
        model = device.read_until(b"\x04\x04>")
        if b"Raspberry Pi Pico 2 W with RP2350" not in model or not model.endswith(b"\x04\x04>"):
            raise RuntimeError("Expected the Pico 2 W with RP2350.")
        device.write(source + b"\x04")
        if device.read(2) != b"OK":
            raise RuntimeError("The Pico did not accept the BMP180 experiment.")
        while True:
            line = device.read_until(size=256)
            if b"\x04" in line or line.startswith(b"Traceback"):
                raise RuntimeError(f"BMP180 test ended on the Pico: {line!r}")
            report = decode(line)
            if report is not None:
                report["timestamp"] = time.time_ns() // 1_000_000
                stage.write_text(json.dumps(report), encoding="utf-8")
                stage.replace(output)
    finally:
        output.unlink(missing_ok=True)
        stage.unlink(missing_ok=True)
        device.write(b"\x03\x03")
        time.sleep(0.25)
        device.write(b"\x02\r\x04")


def stop(_signum, _frame):
    raise KeyboardInterrupt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port", type=Path, help="Verified USB by-id link for the Pico 2 W")
    args = parser.parse_args()
    if args.port.parent != Path("/dev/serial/by-id") or not args.port.is_symlink():
        parser.error("Use the already verified Pico 2 W USB by-id symlink.")
    source = Path(__file__).with_name("read_sensor.py").read_bytes()
    output = Path(os.environ["RUNTIME_DIRECTORY"]) / "latest.json"
    signal.signal(signal.SIGTERM, stop)
    try:
        with serial.Serial(str(args.port), 115200, timeout=1, write_timeout=3, exclusive=True) as device:
            collect(device, source, output)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
