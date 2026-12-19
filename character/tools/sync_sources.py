"""Refresh or verify the source mirror under character/source."""

import argparse
from pathlib import Path
import subprocess
import sys

from snapshot_pi import WEB_SOURCES


ROOT = Path(__file__).resolve().parents[2]
MIRROR = ROOT / "character" / "source"
SCOPES = (
    "luxos/pi5/modules/conversation",
    "luxos/pi5/modules/listening/audio.py",
    "luxos/pi5/modules/listening/recognition.py",
    "luxos/pi5/modules/listening/inference.py",
    "tests/pi5/test_conversation_audit.py",
    "tests/pi5/test_recognition.py",
    "luxos/pi5/modules/playback/audio.py",
    "luxos/pi5/main.py",
    "luxos/pi5/modules/paths.py",
    "deploy/pi5/layout.py",
    "deploy/pi5/wake_assets.py",
    "deploy/pi5/stt_assets.py",
    "deploy/pi5/tts_assets.py",
    "deploy/pi5/tts.lock",
    "deploy/pi5/tts.sha256",
    "luxos/pi5/modules/playback/worker.py",
    "tests/pi5/test_tts.py",
    "deploy/pi5/stt.lock",
    "deploy/pi5/stt.sha256",
    "deploy/pi5/layout.toml",
    "deploy/pi5/model-hashes.txt",
    "deploy/pi5/wheel_cache.py",
    "deploy/pi5/build-requirements.txt",
    "deploy/pi5/mediapipe-requirements.txt",
    "deploy/pi5/opencv-requirements.txt",
    "luxos/pi5/config.example.toml",
    *(f"luxos/web/{name}" for name in WEB_SOURCES),
    "deploy/pi5/install-dependencies.sh",
    "deploy/pi5/lux-voice.service",
    "deploy/pi5/piper-requirements.txt",
    "deploy/pi5/voice-requirements.txt",
    "tests/pi5/test_wake.py",
    "tests/pi5/test_live.py",
    "tests/pi5/test_latency.py",
    "tests/pi5/test_voice_input.py",
)


def source_paths():
    listing = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", *SCOPES],
        cwd=ROOT,
    )
    return {
        Path(entry.decode("utf-8"))
        for entry in listing.split(b"\0")
        if entry and (ROOT / entry.decode("utf-8")).is_file()
    }


def sync(check):
    sources = source_paths()
    if not sources or not all(any(
        name.as_posix() == scope or name.as_posix().startswith(scope + "/")
        for name in sources
    ) for scope in SCOPES):
        raise RuntimeError("Source mirror manifest references missing paths")

    extras = {
        path.relative_to(MIRROR)
        for path in MIRROR.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
    } - sources
    for path in sorted(extras):
        print(f"Review obsolete mirror file: {path}")

    differences = []
    for name in sorted(sources):
        original = (ROOT / name).read_bytes()
        destination = MIRROR / name
        if destination.is_file() and destination.read_bytes() == original:
            continue
        differences.append(name)
        if check:
            print(f"Mirror differs: {name}")
        else:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(original)
    if extras or (check and differences):
        return 1
    print(f"{len(sources)} character source files, {len(differences)} {'different' if check else 'refreshed'}")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    sys.exit(sync(parser.parse_args().check))
