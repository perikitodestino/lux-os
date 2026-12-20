"""Stream a private, verified snapshot of Lux's character from the Pi."""

import argparse
from contextlib import closing
from datetime import datetime, timezone
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import sqlite3
import subprocess
import sys
import tarfile
import tempfile


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = "Lux/character/memory"
DATABASE = DATA_DIR + "/dialogo.sqlite3"
CONFIG_DIR = "Lux/character/profile"
ACTIVE = "Lux/luxos/current"
VOICE_CODE = ACTIVE + "/pi5/modules/conversation"
LEGACY_VOICE = ".local/share/lux-os/pi5/modules/conversation"
LEGACY_DB = ".local/share/lux-conversacion/dialogo.sqlite3"
# This file travels over stdin to the Pi. Keep the web list here so the local
# source mirror and the deployed backup cover exactly the same voice controls.
WEB_SOURCES = (
    "src/components/ConversationControl.tsx", "src/components/TalkControl.tsx",
    "src/components/VoiceMenu.tsx",
    "src/components/Devices.tsx", "src/lib/conversation.ts", "src/lib/device.ts",
    "src/lib/updates.ts", "src/lib/observe.ts", "src/lib/status.ts", "src/lib/system.ts",
    "src/pages/conversation.astro", "src/pages/settings.astro",
    "src/pages/api/conversation.ts", "src/pages/api/settings/conversation.ts", "src/pages/api/settings/voice.ts", "src/pages/api/settings/stt.ts",
    "src/server/conversation.ts", "src/server/paths.ts", "src/styles/voice.css", "src/styles/devices.css",
)


def digest_file(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def stream_snapshot(state_only):
    home = Path.home()
    required = (
        DATABASE, f"{VOICE_CODE}/identity.txt",
        f"{VOICE_CODE}/live_identity.txt", f"{VOICE_CODE}/dialogue.py",
    )
    for name in required:
        if not (home / name).is_file():
            raise FileNotFoundError(name)

    release = (home / ACTIVE).resolve(strict=True)
    if release.parent != home / "Lux/luxos/releases":
        raise RuntimeError("Unexpected release")
    sources = (
        DATA_DIR, CONFIG_DIR, "Lux/config/conversation", "Lux/config/config.toml",
        "Lux/config/secrets/openai.key", f"{ACTIVE}/services/lux-voice.service",
        f"{ACTIVE}/manifest.json", f"{ACTIVE}/pi5/main.py", f"{ACTIVE}/pi5/modules/paths.py",
        VOICE_CODE, f"{ACTIVE}/pi5/modules/listening", f"{ACTIVE}/pi5/modules/playback",
    )
    if not state_only:
        sources += (
            "Lux/runtime/python/voice", "Lux/runtime/whisper", "Lux/runtime/piper",
            "Lux/models/whisper", "Lux/models/piper",
            *(["Lux/models/tts-v1", "Lux/runtime/tts-v1"] if (home / "Lux/models/tts-v1").is_dir() else []),
            *(["Lux/models/wake-v1"] if (home / "Lux/models/wake-v1").is_dir() else []),
        )

    def include(member):
        name = PurePosixPath(member.name)
        if "__pycache__" in name.parts or member.name in database_files:
            return None
        if member.isfile() or member.isdir() or member.issym() or member.islnk():
            return member
        return None

    with tempfile.TemporaryDirectory(prefix="lux-character-", dir=home / "Lux/tmp/deployment") as directory:
        work = Path(directory)
        snapshots = {}
        database_files = set()
        for source in sorted((home / DATA_DIR).glob("dialogo*.sqlite3")):
            target = work / source.name
            with closing(sqlite3.connect(f"{source.as_uri()}?mode=ro", uri=True)) as original:
                with closing(sqlite3.connect(target)) as copy:
                    original.backup(copy, pages=128)
                    if copy.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                        raise RuntimeError(f"SQLite integrity check failed for {source.name}")
            name = source.relative_to(home).as_posix()
            snapshots[name] = target
            database_files.update(name + suffix for suffix in ("", "-wal", "-shm", "-journal"))

        included = [path for path in sources if (home / path).exists()]
        manifest = {
            "format": 2,
            "profile_present": (home / CONFIG_DIR / "profile.txt").is_file(),
            "weights": {str(f.relative_to(home)): digest_file(f)
                        for folder in included if folder.startswith("Lux/models/")
                        for f in (home / folder).rglob("*") if f.is_file()},
            "release": release.name,
            "scope": "state" if state_only else "full",
            "created_utc": datetime.now(timezone.utc).isoformat(),
            "sources": included,
            "missing_optional": sorted(set(sources) - set(included)),
            "sqlite": sorted(snapshots),
        }
        meta = work / "snapshot.json"
        meta.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        with gzip.GzipFile(fileobj=sys.stdout.buffer, mode="wb", compresslevel=1) as output:
            with tarfile.open(fileobj=output, mode="w|") as archive:
                archive.add(meta, "snapshot.json")
                for name, copy in snapshots.items():
                    archive.add(copy, name)
                for name in included:
                    archive.add(home / name, name, filter=include)
        if (home / ACTIVE).resolve() != release:
            raise RuntimeError("Release changed during backup")


def verify_snapshot(path, working_directory):
    with gzip.open(path, "rb") as compressed, tarfile.open(fileobj=compressed, mode="r|") as archive:
        members = iter(archive)
        first = next(members)
        if first.name != "snapshot.json" or not first.isfile():
            raise RuntimeError("Missing snapshot manifest")
        with archive.extractfile(first) as metadata:
            manifest = json.load(metadata)
        legacy = manifest["format"] == 1
        if not legacy and manifest["format"] != 2:
            raise RuntimeError("Unsupported snapshot")
        code = LEGACY_VOICE if legacy else VOICE_CODE
        database_name = LEGACY_DB if legacy else DATABASE
        profile = ".config/lux-conversacion/profile.txt" if legacy else f"{CONFIG_DIR}/profile.txt"
        weights = dict(manifest.get("weights", {}))
        populated = set()
        checked = set()
        names = set()
        live_sources = {}
        for member in members:
            if member.name in names:
                raise RuntimeError(f"Duplicate snapshot entry: {member.name}")
            names.add(member.name)
            if member.isfile() and member.size:
                populated.add(member.name)
            if member.name in weights:
                with archive.extractfile(member) as f:
                    if hashlib.file_digest(f, "sha256").hexdigest() != weights.pop(member.name):
                        raise RuntimeError("Model checksum failed")
            if member.name.startswith(code + "/") and member.isfile():
                with archive.extractfile(member) as content:
                    live_sources[Path(member.name).name] = hashlib.file_digest(content, "sha256").hexdigest()
            if member.name not in manifest["sqlite"]:
                continue
            if not member.isfile() or not re.fullmatch(r"dialogo[\w-]*\.sqlite3", Path(member.name).name):
                raise RuntimeError("Unexpected SQLite entry")
            database = working_directory / Path(member.name).name
            with archive.extractfile(member) as source, database.open("wb") as target:
                while chunk := source.read(1024 * 1024):
                    target.write(chunk)
            with closing(sqlite3.connect(f"{database.as_uri()}?mode=ro", uri=True)) as connection:
                tables = {r[0] for r in connection.execute("select name from sqlite_master where type='table'")}
                if not legacy and not {"threads", "turns", "memory", "memory_actions", "search_turns"} <= tables:
                    raise RuntimeError("Invalid conversation schema")
                if connection.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                    raise RuntimeError(f"Local integrity check failed for {database.name}")
            checked.add(member.name)
        while compressed.read(1024 * 1024):
            pass

    mandatory = {database_name, profile, f"{code}/identity.txt", f"{code}/live_identity.txt", f"{code}/dialogue.py"}
    if not legacy:
        if manifest.get("profile_present") is False:
            mandatory.remove(profile)
        elif profile in names:
            populated.add(profile)  # An intentionally empty profile is valid.
        mandatory.update({f"{ACTIVE}/manifest.json", f"{ACTIVE}/pi5/modules/paths.py",
                          "Lux/config/config.toml", f"{ACTIVE}/services/lux-voice.service"})
        if manifest["scope"] == "full":
            mandatory.update({"Lux/models/whisper/ggml-base.bin", "Lux/runtime/whisper/bin/whisper-cli",
                              "Lux/runtime/piper/venv/pyvenv.cfg", "Lux/runtime/python/voice/pyvenv.cfg"})
            if "weights" in manifest:
                mandatory.update({"Lux/models/wake-v1/silero.onnx", "Lux/models/wake-v1/libvosk.so"})
                for voice in ("es_ES-sharvard-medium", "es_ES-carlfm-x_low"):
                    mandatory.update("Lux/models/piper/" + voice + ext for ext in (".onnx", ".onnx.json"))
                hashes = ROOT.parent / "deploy/pi5"
                for line in (hashes / "model-hashes.txt").read_text().splitlines():
                    digest, name = line.split()
                    if name.startswith(("models/wake-v1/", "models/piper/", "models/whisper/")):
                        if manifest["weights"].get("Lux/" + name) != digest:
                            raise RuntimeError("Invalid wake, voice or base model")
                if any(name.startswith("Lux/models/tts-v1/") for name in names):
                    mandatory.update({"Lux/models/tts-v1/catalog.json", "Lux/runtime/tts-v1/libs/torch/__init__.py"})
                    for line in (hashes / "tts.sha256").read_text().splitlines():
                        digest, name = line.split()
                        if manifest["weights"].get("Lux/models/tts-v1/" + name) != digest:
                            raise RuntimeError("Missing or invalid TTS weight")
                for line in (hashes / "stt.sha256").read_text().splitlines():
                    digest, name = line.split()
                    target = "Lux/models/whisper/stt-v1/" + name.removeprefix("models/")
                    if manifest["weights"].get(target) != digest:
                        raise RuntimeError("Missing or invalid STT weight")
        mandatory.update({f"{code}/service.py", f"{code}/hardware.txt", f"{ACTIVE}/pi5/main.py"})
    if weights or not mandatory.issubset(names if legacy else populated) or checked != set(manifest["sqlite"]) or database_name not in checked:
        raise RuntimeError("Snapshot missing required files or verified database")
    manifest["verified_local_sqlite"] = sorted(checked)
    manifest["file_entries"] = len(names)
    manifest["deployed_voice_sha256"] = live_sources
    return manifest


def take_snapshot(host, identity, timeout, state_only):
    snapshots = ROOT / "private" / "snapshots"
    snapshots.mkdir(parents=True, exist_ok=True)
    label = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    with tempfile.TemporaryDirectory(prefix=".staging-", dir=snapshots) as directory:
        working = Path(directory)
        result = working / label
        result.mkdir()
        bundle = result / "character.tar.gz"
        ssh = ["ssh", "-T", "-o", "BatchMode=yes", "-o", "ConnectTimeout=6"]
        if identity:
            ssh += ["-i", str(identity)]
        ssh += [host, "python3", "-", "--remote"]
        if state_only:
            ssh.append("--state-only")
        with bundle.open("xb") as target:
            subprocess.run(ssh, input=Path(__file__).read_bytes(), stdout=target,
                           check=True, timeout=timeout)
        manifest = verify_snapshot(bundle, working)
        with bundle.open("rb") as source:
            manifest["archive_sha256"] = hashlib.file_digest(source, "sha256").hexdigest()
        manifest["archive_bytes"] = bundle.stat().st_size
        (result / "verification.json").write_text(
            json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
        )
        destination = snapshots / label
        os.rename(result, destination)
    print(f"Verified snapshot: {destination}")
    print(f"SQLite integrity: {len(manifest['verified_local_sqlite'])} databases")
    print(f"Archive: {manifest['archive_bytes']:,} bytes")


def main():
    if sys.argv[1:] in (["--remote"], ["--remote", "--state-only"]):
        stream_snapshot("--state-only" in sys.argv)
        return
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="destino@lux.local")
    parser.add_argument("--identity", type=Path, default=Path.home() / ".ssh/pi5_ed25519")
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--state-only", action="store_true", help="omit Whisper/Piper installations and models")
    parser.add_argument("--verify", type=Path, help="verify an existing local archive without SSH")
    args = parser.parse_args()
    if args.verify:
        bundle = args.verify.resolve()
        with bundle.with_name("verification.json").open(encoding="utf-8") as file:
            expected = json.load(file)["archive_sha256"]
        with bundle.open("rb") as file:
            if hashlib.file_digest(file, "sha256").hexdigest() != expected:
                raise RuntimeError("Archive SHA-256 does not match verification.json")
        # Inspect the database inside the private directory, not a shared temp location.
        with tempfile.TemporaryDirectory(prefix=".check-", dir=bundle.parent) as temp:
            manifest = verify_snapshot(bundle, Path(temp))
        print(f"SHA-256 and {len(manifest['verified_local_sqlite'])} SQLite databases OK")
        return
    if not re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.@:\[\]-]*", args.host):
        parser.error("invalid SSH host")
    take_snapshot(args.host, args.identity, args.timeout, args.state_only)


if __name__ == "__main__":
    main()
