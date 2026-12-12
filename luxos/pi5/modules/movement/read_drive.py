"""Read the Pico RC telemetry from the Pi's USB serial port."""
import tomllib
import json
import os
from pathlib import Path
import time

import serial


def configured_port():
    config = Path.home() / ".config/lux-os/config.toml"
    settings = tomllib.loads(config.read_text(encoding="utf-8"))
    port = settings.get("movement", {}).get("port")
    if port is None:
        # Existing installations paired the robot before the dedicated reader.
        port = settings.get("modules", {}).get("conversation", {}).get("pico_port")
    if not port or Path(port).parent != Path("/dev/serial/by-id"):
        raise ValueError("Configure movement.port with the verified robot USB by-id path")
    return port


def run():
    port = configured_port()
    output = Path(os.environ["XDG_RUNTIME_DIR"]) / "lux-drive" / "latest.json"
    temporary = output.with_suffix(".tmp")
    while True:
        try:
            if Path(port).exists():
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
