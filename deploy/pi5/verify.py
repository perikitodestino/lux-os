"""Read-only checks. Never request capture, audio output, API tokens or motor actions."""
import sys
sys.dont_write_bytecode = True

from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import time
import tomllib
from urllib.error import HTTPError
from urllib.request import urlopen

from layout import ROOT, UNITS, check_release, current, digest, release, require, safe


def systemctl(*args):
    return subprocess.check_output(["systemctl", "--user", *args], text=True, timeout=60).strip()


def services():
    result = {}
    for unit in UNITS:
        state = systemctl("show", unit, "-p", "ActiveState", "--value")
        require(state in ("active", "inactive"), f"{unit}: {state}")
        result[unit] = (state == "active", systemctl("show", unit, "-p", "UnitFileState", "--value"))
    return result


def get(path):
    with urlopen("http://127.0.0.1:4321" + path, timeout=6) as response:
        require(response.status == 200, f"HTTP error: {path}")
        return json.load(response) if path.startswith("/api/") else response.read()


def idle(states, changed=UNITS):
    voice = states["lux-voice"][0] and bool({"lux-web", "lux-voice"}.intersection(changed))
    drive = states["lux-drive"][0] and "lux-drive" in changed
    if states["lux-web"][0] and "lux-web" in changed:
        player = get("/api/player")
        require(not any(player.get(k) for k in ("playing", "paused", "uploading", "name")), "Player busy")
        try:
            testing = get("/api/audio/volume").get("testing")
        except HTTPError as exc:
            if exc.code != 503:
                raise
            testing = False  # an unplugged output is valid
        require(not testing, "Speaker test running")
    if states["lux-web"][0]:
        if voice:
            require(get("/api/conversation?client=" + "a"*32)["state"] == "idle", "Voice busy")
        if drive:
            require(get("/api/drive").get("link") == "offline", "Robot connected, coordinate maintenance first")
    elif voice or drive:
        raise RuntimeError("Cannot verify idle state without web")
    if drive:
        require(not any(Path("/dev/serial/by-id").glob("*MicroPython*")), "Verify Pico before maintenance")


def preferences():
    def read(name, default):
        path = safe(ROOT, "config/conversation/" + name)
        return path.read_text().strip() if path.exists() else default

    enabled = read("enabled", "off")
    mode = read("mode", "classic")
    stt = read("stt", "base")
    require(stt in {"base", "q8", "hitz8", "fast"}, "Invalid STT setting")
    pause = int(read("pause_ms", "1000"))
    require(pause in (1000, 2000, 3000, 4000, 5000), "Invalid speech pause")
    follow = int(read("follow", "0"))
    require(follow in (0, 5, 10, 15, 20, 30, 45, 60), "Invalid follow window")
    wake = read("wake", "off")
    require(wake in {"off", "on", "test"}, "Unknown wake setting")
    voice = read("voice", "es_ES-sharvard-medium")
    require(enabled in {"on", "off"} and mode in {"classic", "live"}, "Invalid voice settings")
    path = safe(ROOT, "models/tts-v1/catalog.json")
    catalog = json.loads(path.read_text()) if path.exists() else {}
    require(voice in {"es_ES-sharvard-medium", "es_ES-carlfm-x_low", *catalog.get("voices", {})}, "Unknown voice")
    require(read("notice", "auto") in {"auto", *catalog.get("notices", {})}, "Unknown notice")
    return {"stt": stt, "enabled": enabled == "on", "mode": mode, "voice": voice, "wake": wake, "follow": follow, "pauseMs": pause}


def data():
    config = tomllib.loads(safe(ROOT, "config/config.toml").read_text())
    conversation = config["modules"].get("conversation", {})
    require(not {"pico_port", "enabled"}.intersection(conversation)
            and "voice" not in config.get("playback", {}), "Duplicate configuration")
    memory = safe(ROOT, "character/memory")
    require((memory / "dialogo.sqlite3").is_file() or not preferences()["enabled"], "Missing active database")
    for item in memory.glob("dialogo*.sqlite3"):
        path = safe(memory, item.name)
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
            require(db.execute("PRAGMA integrity_check").fetchall() == [("ok",)], "Database integrity")
    for path in safe(ROOT, "config/secrets").iterdir():
        require(path.is_file() and not path.is_symlink() and path.stat().st_mode & 0o077 == 0,
                f"Check private file: {path.name}")
    return preferences()


def runtime(folder):
    import tempfile
    with tempfile.TemporaryDirectory(dir=safe(ROOT, "tmp/deployment")) as workspace:
        check_runtime(folder, workspace)


def check_runtime(folder, workspace):
    tools = folder / "tools/maintenance"
    for line in (tools / "model-hashes.txt").read_text().splitlines():
        expected, asset = line.split()
        require(digest(safe(ROOT, asset)) == expected, f"Asset changed: {asset}")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", XDG_CACHE_HOME=str(ROOT / "cache"),
               TMPDIR=workspace)
    if (tools / "stt.sha256").exists():
        entries = (tools / "stt.sha256").read_text().splitlines()
        require(len(entries) == 6 and (tools / "stt.lock").is_file(), "Missing STT inventory")
        for line in entries:
            expected, path = line.split()
            model = "models/whisper/stt-v1/" + path.removeprefix("models/")
            require(digest(safe(ROOT, model)) == expected, "Invalid STT model " + path)
        probe = """
from modules.listening.recognition import Engines, ResidentCapture
for key in ("fast",):
    engines = Engines(2)
    try:
        capture = ResidentCapture(None, engines, key)
        capture.samples.write_bytes(bytes(16000))
        capture.stop()
        if not isinstance(capture.transcript(), str):
            raise RuntimeError("Invalid STT response")
        capture.temp.cleanup()
    finally:
        engines.close()
"""
        subprocess.run([ROOT / "runtime/python/voice/bin/python", "-B", "-c", probe],
                       cwd=folder / "pi5", env=env, check=True, timeout=90)
    for name, env_dir, imports in [
        ("voice", "python/voice", "serial, websockets.asyncio.client, modules.conversation.service, modules.conversation.live, modules.sensors.service, modules.movement.read_drive"),
        ("piper", "piper/venv", "piper_tts"),
        ("opencv", "vision/opencv", "cv2"),
        ("mediapipe", "vision/mediapipe", "mediapipe, cv2"),
    ]:
        packages = [s.split()[0].split("==") for s in (tools / (name+"-requirements.txt")).read_text().splitlines()]
        script = ("from importlib.metadata import version\nimport " + imports + "\n"
                  f"for pkg,v in {packages!r}:\n if version(pkg) != v: raise RuntimeError(pkg)")
        subprocess.run([ROOT / "runtime" / env_dir / "bin/python", "-B", "-c", script],
                       cwd=folder / "pi5", env=env, check=True, timeout=45)
    subprocess.run([ROOT / "runtime/whisper/bin/whisper-cli", "--help"], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
    if (ROOT / "config/config.toml").is_file():
        subprocess.run(["python3", "-B", "main.py", "--list"], cwd=folder / "pi5", check=True, timeout=10)


def pages():
    manifest = json.loads((release(current()) / "manifest.json").read_text())
    routes = set()
    for path in manifest["sources"]:
        if path.startswith("luxos/web/src/pages/") and path.endswith(".astro"):
            parts = path.removeprefix("luxos/web/src/pages/").removesuffix(".astro").split("/")
            if parts[-1] == "index":
                parts.pop()
            routes.add("/" + "/".join(parts) + ("/" if parts else ""))
    require("/" in routes, "No dashboard route")
    for route in sorted(routes):
        require(b"<html" in get(route), f"Invalid page: {route}")
    print("Verified pages:", len(routes))


def health(expected, prefs):
    deadline = time.monotonic() + 28
    while True:
        try:
            require(services() == expected, "Service states changed")
            require(preferences() == prefs, "Voice preferences changed")
            runtime_dir = Path(os.environ["XDG_RUNTIME_DIR"])
            if expected["lux-voice"][0]:
                require((runtime_dir / "lux-voice/control.sock").is_socket(), "No voice socket")
            if expected["lux-os"][0]:
                config = tomllib.loads((ROOT / "config/config.toml").read_text())
                if config["modules"].get("sensors", {}).get("enabled"):
                    require((runtime_dir / "lux-claps.sock").is_socket(), "No sensor socket")
            if expected["lux-web"][0]:
                require(b"<html" in get("/"), "Panel not ready")
                state = get("/api/settings/conversation")
                expected_api = dict(enabled=prefs["enabled"], mode=prefs["mode"], running=expected["lux-voice"][0])
                if (release(current()) / "pi5/modules/conversation/wake.py").is_file():
                    expected_api["wake"] = prefs["wake"]
                voice_settings = (release(current()) / "pi5/modules/conversation/preference.py").read_text()
                if "def pause_ms(" in voice_settings:
                    expected_api["pauseMs"] = prefs["pauseMs"]
                if "def follow_seconds(" in voice_settings:
                    expected_api["follow"] = prefs["follow"]
                if "def effective_mode(" in (release(current()) / "pi5/main.py").read_text():
                    expected_api["effective"] = prefs["mode"] if expected["lux-voice"][0] else None
                require(state == expected_api, "Voice API mismatch")
                if (release(current()) / "pi5/modules/listening/recognition.py").is_file():
                    stt = get("/api/settings/stt")
                    manifest = release(current()) / "tools/maintenance/stt.sha256"
                    expected_models = {"base", "q8", "hitz8", "fast"}
                    available = set(stt["models"])
                    if manifest.is_file() and len(manifest.read_text().splitlines()) == 10:
                        # Accept the previous release during deployment rollback.
                        models_ok = expected_models < available and len(available) == 5
                    else:
                        models_ok = available == expected_models
                    require(stt["stt"] == prefs["stt"] and models_ok, "STT mismatch")
                require(get("/api/settings/voice")["voice"] == prefs["voice"], "TTS preference mismatch")
                require("link" in get("/api/drive"), "Invalid drive API")
                require("playing" in get("/api/player"), "Invalid player API")
                if expected["lux-voice"][0]:
                    require(get("/api/conversation?client=" + "a"*32)["mode"] == prefs["mode"], "Voice mode mismatch")
            break
        except (OSError, RuntimeError, ValueError, KeyError, subprocess.SubprocessError):
            if time.monotonic() >= deadline:
                raise
            time.sleep(1)
    if expected["lux-web"][0] and current():
        pages()
    print("Health checks passed:", [u for u in expected if expected[u][0]], prefs, flush=True)


def verify():
    folder = release(current())
    meta = check_release(folder)
    runtime(folder)
    prefs = data()
    expected = services()
    require(not expected["lux-voice"][0] or prefs["enabled"], "Voice active against preference")
    health(expected, prefs)
    print("Verified", meta["id"], meta["commit"])


if __name__ == "__main__":
    verify()
