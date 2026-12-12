"""Run the IMU experiment in Pico RAM and publish the latest USB sample."""
import argparse
import json
import os
from pathlib import Path
import signal
import time

import serial


def decode(line):
    fields = line.strip().split()
    if fields == [b"IMU", b"missing"]:
        return {"state": "missing"}
    if fields[:2] == [b"IMU", b"identity"] and len(fields) == 3 and fields[2].isdigit():
        return {"state": "identity", "identity": int(fields[2])}
    if fields[:2] == [b"IMU", b"sample"] and len(fields) == 9:
        try:
            identity, *values = map(int, fields[2:])
        except ValueError:
            return None
        if all(-32768 <= value <= 32767 for value in values):
            return {
                "state": "live",
                "identity": identity,
                "acceleration": [value / 16384 for value in values[:3]],
                "rotation": [value / 131 for value in values[3:]],
            }


def collect(device, source, output, gyro_bias):
    stage = output.with_suffix(".tmp")
    try:
        device.write(b"\x03\x03")
        time.sleep(0.25)
        device.reset_input_buffer()
        device.write(b"\x01")
        if b"raw REPL" not in device.read_until(b">"):
            raise RuntimeError("The Pico did not enter raw REPL.")
        device.write(source + b"\x04")
        if device.read(2) != b"OK":
            raise RuntimeError("The Pico did not accept the IMU experiment.")
        while True:
            line = device.read_until(size=256)
            if line.startswith(b"Traceback") or b"\x04" in line:
                raise RuntimeError(f"The Pico stopped the IMU experiment: {line!r}")
            report = decode(line)
            if report is not None:
                if report["state"] == "live":
                    report["rotation"] = [
                        value - bias for value, bias in zip(report["rotation"], gyro_bias)
                    ]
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
    parser.add_argument("port")
    parser.add_argument(
        "--gyro-bias", nargs=3, type=float, default=(0.0, 0.0, 0.0),
        metavar=("X", "Y", "Z"), help="Stationary gyro means to subtract, in degrees per second.",
    )
    args = parser.parse_args()
    source = Path(__file__).with_name("read_imu.py").read_bytes()
    output = Path(os.environ["RUNTIME_DIRECTORY"]) / "latest.json"
    signal.signal(signal.SIGTERM, stop)
    try:
        with serial.Serial(args.port, 115200, timeout=1, write_timeout=3, exclusive=True) as device:
            collect(device, source, output, args.gyro_bias)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
