"""Use the HW-040 as a temporary volume control via Pico USB and the Lux panel."""
import argparse
from contextlib import contextmanager, ExitStack
import json
import os
from pathlib import Path
import re
import signal
import subprocess
from tempfile import NamedTemporaryFile
import time
import tomllib
from urllib.request import Request, urlopen

import serial


ROOT = Path(__file__).resolve().parents[2]
BASE = "http://127.0.0.1:4321"
CHANGES = {b"ENC up": {"delta": 5}, b"ENC down": {"delta": -5}, b"ENC mute": {"toggleMute": True}}


def systemctl(*args, check=True):
    return subprocess.run(["systemctl", "--user", *args], check=check, timeout=25)


@contextmanager
def release_voice_port(port):
    config = Path.home() / ".config/lux-os/config.toml"
    text = config.read_text(encoding="utf-8")
    expected = tomllib.loads(text)
    voice = expected["modules"]["conversation"]
    configured = voice.get("pico_port")
    if not configured or Path(configured).resolve() != Path(port).resolve():
        yield
        return

    if systemctl("is-active", "--quiet", "lux-voice.service", check=False).returncode == 0:
        with urlopen(BASE + "/api/conversation?client=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", timeout=4) as response:
            if json.load(response)["state"] != "idle":
                raise RuntimeError("Espera a que termine el turno de Lux.")

    without_port = re.sub(r"(?m)^[ \t]*pico_port[ \t]*=.*(?:\n|$)", "", text)
    del voice["pico_port"]
    if tomllib.loads(without_port) != expected:
        raise RuntimeError("No se pudo liberar el USB sin modificar otros ajustes.")

    drop_in = Path(os.environ["XDG_RUNTIME_DIR"]) / "systemd/user/lux-voice.service.d/90-encoder-bench.conf"
    drop_in.parent.mkdir(parents=True, exist_ok=True)
    with ExitStack() as cleanup:
        temporary = cleanup.enter_context(NamedTemporaryFile(mode="w", encoding="utf-8", dir=config.parent))
        temporary.write(without_port)
        temporary.flush()
        with drop_in.open("x", encoding="utf-8") as unit:
            cleanup.callback(drop_in.unlink, missing_ok=True)
            unit.write(
                "[Service]\nExecStart=\n"
                f'ExecStart="{ROOT}/voice-env/bin/python" -u "{ROOT}/main.py" '
                f'--config "{temporary.name}" --module conversation\n'
            )
        try:
            systemctl("daemon-reload")
            systemctl("try-restart", "lux-voice.service")
            yield
        finally:
            drop_in.unlink(missing_ok=True)
            systemctl("daemon-reload")
            systemctl("try-restart", "lux-voice.service")


def adjust(change):
    request = Request(BASE + "/api/audio/volume", data=json.dumps(change).encode(), method="PATCH",
                      headers={"Content-Type": "application/json", "Origin": BASE})
    with urlopen(request, timeout=4) as response:
        state = json.load(response)
    print(f"Volumen {state['volume']}% · silencio {'sí' if state['muted'] else 'no'}", flush=True)


def run_encoder(device, source, trace):
    try:
        device.write(b"\x03\x03")
        time.sleep(0.25)
        device.reset_input_buffer()
        device.write(b"\x01")
        if b"raw REPL" not in device.read_until(b">"):
            raise RuntimeError("La Pico no entró en el REPL.")
        device.write(source + b"\x04")
        if device.read(2) != b"OK" or device.read_until(size=128).strip() != b"ENC ready":
            raise RuntimeError("La Pico no arrancó la prueba del encoder.")
        print("Encoder listo en GP10, GP11 y GP12.", flush=True)
        while True:
            line = device.read_until(size=128).strip()
            if line.startswith(b"Traceback") or b"\x04" in line:
                raise RuntimeError("Se detuvo el programa temporal de la Pico.")
            if trace and line.startswith(b"ENC "):
                print(line.decode("ascii", errors="replace"), flush=True)
                continue
            if line in CHANGES:
                try:
                    adjust(CHANGES[line])
                except OSError as error:
                    print(f"No se pudo ajustar el audio: {error}", flush=True)
    finally:
        device.write(b"\x03\x03")
        time.sleep(0.25)
        device.write(b"\x02\r\x04")


def interrupt(_signal, _frame):
    raise KeyboardInterrupt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port")
    parser.add_argument("--trace", action="store_true", help="Mostrar niveles sin ajustar el audio.")
    args = parser.parse_args()
    source = Path(__file__).with_name("read_encoder.py").read_bytes()
    if args.trace:
        source = b"TRACE = True\n" + source
    signal.signal(signal.SIGTERM, interrupt)
    try:
        with release_voice_port(args.port), serial.Serial(args.port, 115200, timeout=2, write_timeout=3,
                                                       exclusive=True) as device:
            run_encoder(device, source, args.trace)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
