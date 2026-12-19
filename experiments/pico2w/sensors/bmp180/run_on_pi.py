"""Run the BMP180 and DHT11 bench test in Pico W RAM and update the panel."""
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


def decode_dht(line):
    fields = line.strip().split()
    if fields == [b"DHT11", b"missing"]:
        return {"state": "missing"}
    if len(fields) == 4 and fields[:2] == [b"DHT11", b"sample"]:
        try:
            temperature, humidity = map(float, fields[2:])
        except ValueError:
            return None
        if 0 <= temperature <= 50 and 0 <= humidity <= 100:
            return {"state": "live", "temperature": temperature, "humidity": humidity}
        return {"state": "range"}
    return None


def publish(output, sample):
    stage = output.with_suffix(".tmp")
    stage.write_text(json.dumps(sample), encoding="utf-8")
    stage.replace(output)


def collect(device, source, output):
    touch_file = output.with_name("touch.json")
    sound_file = output.with_name("sound.json")
    try:
        device.write(b"\x02\r\x03\x03")
        time.sleep(0.3)
        device.reset_input_buffer()
        device.write(b"\x01")
        if b"raw REPL" not in device.read_until(b">"):
            raise RuntimeError("The Pico did not enter raw REPL.")
        device.write(b"import os; print(os.uname().machine)\x04")
        model = device.read_until(b"\x04\x04>")
        if b"Raspberry Pi Pico W with RP2040" not in model or not model.endswith(b"\x04\x04>"):
            raise RuntimeError("Expected the Pico W with RP2040.")
        device.write(source + b"\x04")
        if device.read(2) != b"OK":
            raise RuntimeError("The Pico did not accept the BMP180 experiment.")
        bmp, dht = {"state": "offline"}, {"state": "offline"}
        while True:
            line = device.read_until(size=256)
            if b"\x04" in line or line.startswith(b"Traceback"):
                raise RuntimeError(f"BMP180 test ended on the Pico: {line!r}")
            if line.startswith(b"TOUCH "):
                fields = line.split()
                if len(fields) == 3 and fields[1].isdigit() and fields[2] in (b"0", b"1"):
                    publish(touch_file, {
                        "taps": int(fields[1]), "pressed": fields[2] == b"1",
                        "timestamp": time.time_ns() // 1_000_000,
                    })
                continue
            fields = line.split()
            if len(fields) == 5 and fields[0] == b"SOUND" and all(field.isdigit() for field in fields[1:]):
                low, high, level, edges = map(int, fields[1:])
                publish(sound_file, {
                    "low": low, "high": high, "level": level, "edges": edges,
                    "timestamp": time.time_ns() // 1_000_000,
                })
                continue
            report = decode(line)
            report_dht = decode_dht(line)
            timestamp = time.time_ns() // 1_000_000
            if report is not None:
                bmp = {**report, "timestamp": timestamp}
            elif report_dht is not None:
                dht = {**report_dht, "timestamp": timestamp}
            else:
                continue
            publish(output, {**bmp, "dht11": dht})
    finally:
        for path in (output, touch_file, sound_file):
            path.unlink(missing_ok=True)
            path.with_suffix(".tmp").unlink(missing_ok=True)
        device.write(b"\x03\x03")
        time.sleep(0.25)
        device.write(b"\x02\r\x04")


def stop(_signum, _frame):
    raise KeyboardInterrupt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port", type=Path, help="Verified USB by-id link for the Pico W")
    parser.add_argument("--touch", action="store_true", help="Also enable the GP16 touch controller")
    parser.add_argument("--sound", action="store_true", help="Run the GP26/GP17 sound experiment")
    args = parser.parse_args()
    if args.sound and args.touch:
        parser.error("Choose either the sound or shared climate/touch experiment.")
    if args.port.parent != Path("/dev/serial/by-id") or not args.port.is_symlink():
        parser.error("Use the already verified Pico W USB by-id symlink.")
    pairing = Path.home() / "Lux/config/secrets/pico-link.json"
    robot = json.loads(pairing.read_text())["uid"]
    if not robot or robot.lower() in args.port.name.lower():
        parser.error("Robot USB reserved for lux-drive")
    source = Path(__file__).with_name("read_sensor.py").read_bytes()
    if args.sound:
        sound = Path(__file__).resolve().parents[1] / "sound/read_sound.py"
        source = sound.read_bytes() + b"\nread_sound()\n"
    if args.touch:
        touch = Path(__file__).resolve().parents[2] / "inputs/touch/read_touch.py"
        source = touch.read_bytes() + b"\n" + source
    output = Path(os.environ["RUNTIME_DIRECTORY"]) / "latest.json"
    signal.signal(signal.SIGTERM, stop)
    try:
        with serial.Serial(str(args.port), 115200, timeout=1, write_timeout=3, exclusive=True) as device:
            collect(device, source, output)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
