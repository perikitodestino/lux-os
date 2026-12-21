"""Rehearse a Lux recovery from local backups, offline and without running ARM code."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import tomllib

REPO = Path(__file__).resolve().parents[1]
DEPLOY = REPO / "deploy/pi5"
sys.path.insert(0, str(DEPLOY))
sys.path.insert(0, str(REPO))
from character.tools.snapshot_pi import verify_snapshot
from layout import require, safe
from tools.stage_recovery import digest, files, prepare, write_file


def verified(folder, scope):
    archive = safe(folder, "character.tar.gz")
    expected = json.loads(safe(folder, "verification.json").read_text(encoding="utf-8"))
    require(archive.stat().st_size == expected["archive_bytes"], "Wrong size or LFS pointer")
    require(digest(archive) == expected["archive_sha256"], "Archive digest mismatch")
    with tempfile.TemporaryDirectory(prefix="lux-verify-") as work:
        manifest = verify_snapshot(archive, Path(work))
    require(manifest["format"] == 2 and manifest["scope"] == scope, f"Expected {scope} v2")
    for key in ("format", "release", "scope", "sqlite", "verified_local_sqlite", "profile_present",
                "weights", "created_utc", "sources", "missing_optional", "deployed_voice_sha256", "file_entries"):
        require(key in manifest and manifest[key] == expected.get(key), f"Manifest mismatch: {key}")
    return manifest


def check_stt(stage):
    entries = (DEPLOY / "stt.sha256").read_text().splitlines()
    require(len(entries) == 6 and (DEPLOY / "stt.lock").stat().st_size, "Missing STT inventory")
    for entry in entries:
        expected, name = entry.split()
        path = safe(stage, name)
        require(path.is_file() and digest(path) == expected, f"Invalid STT asset: {name}")


def run_isolated(home, command):
    # Use the actual installer/reader with a disposable HOME. Check isolation before any writes.
    code = ("import sys,os,json; from pathlib import Path; sys.path.insert(0,os.getcwd()); import layout; "
            "layout.require(layout.ROOT == Path(sys.argv[1]) / 'Lux', 'Unexpected home'); "
            + command)
    return subprocess.check_output(
        [sys.executable, "-I", "-B", "-c", code, str(home)], cwd=DEPLOY, text=True,
        env=dict(os.environ, HOME=str(home), USERPROFILE=str(home)), stderr=subprocess.PIPE)


def preferences(home):
    try:
        return json.loads(run_isolated(home, "import verify; print(json.dumps(verify.preferences()))"))
    except subprocess.CalledProcessError as error:
        raise RuntimeError("Invalid preferences or missing voice catalog") from error


def stage_assets(archive, home):
    root = home / "Lux"
    stage = root / "tmp/deployment"
    (root / "models").mkdir(parents=True)
    (root / "runtime").mkdir()
    # Only dist-info metadata is needed for the real TTS dependency check on a non-ARM host.
    with tarfile.open(archive, "r|gz") as bundle:
        for item in bundle:
            if not item.isfile():
                continue
            name = item.name
            if name.startswith("Lux/models/whisper/stt-v1/"):
                dest = "stt-import/models/" + name.removeprefix("Lux/models/whisper/stt-v1/")
            elif name.startswith("Lux/models/tts-v1/"):
                dest = "tts-v1/weights/" + name.removeprefix("Lux/models/tts-v1/")
            elif (name.startswith(("Lux/runtime/tts-v1/libs/", "Lux/runtime/tts-v1/extra/"))
                  and len(name.split("/")) == 6 and name.endswith(".dist-info/METADATA")):
                dest = "tts-v1/" + name.removeprefix("Lux/runtime/tts-v1/")
            else:
                continue
            with bundle.extractfile(item) as source:
                write_file(stage, dest, source)
    check_stt(stage / "stt-import")
    catalog = json.loads((stage / "tts-v1/weights/catalog.json").read_text(encoding="utf-8"))
    try:
        run_isolated(home, "import tts_assets; tts_assets.install()")
    except subprocess.CalledProcessError as error:
        raise RuntimeError("TTS import failed. Check tts.lock, tts.sha256 and catalog.") from error
    require(catalog == json.loads((root / "models/tts-v1/catalog.json").read_text()),
            "Backup and rebuilt TTS catalogs differ")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", type=Path, required=True, help="directory with the full backup")
    parser.add_argument("--state", type=Path, required=True, help="directory with the selected state")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--config", type=Path, help="independent copy of backup.py config")
    mode.add_argument("--character-only", action="store_true", help="skip integral configuration")
    args = parser.parse_args()
    full, state = args.full.resolve(strict=True), args.state.resolve(strict=True)
    resources = verified(full, "full")
    current = verified(state, "state")
    print("Verified snapshots:", resources["release"], current["release"],
          "SQLite:", len(current["sqlite"]), "profile:", current["profile_present"])
    with tempfile.TemporaryDirectory(prefix="lux-rehearse-") as tmp:
        home = Path(tmp).resolve()
        target = home / "Lux"
        config = args.config.resolve(strict=True) if args.config else None
        shared = prepare(state / "character.tar.gz", current, config, target)
        if config:
            print("Configuration entries:", len(files(config)) - 1,
                  "restored:", len(files(target / "config")))
        else:
            print("Character only. Independent Pi configuration NOT checked.")
        with (target / "config/config.toml").open("rb") as source:
            settings = tomllib.load(source)
        require(not {"pico_port", "enabled"}.intersection(settings["modules"].get("conversation", {}))
                and "voice" not in settings.get("playback", {}), "Duplicate configuration")
        stage_assets(full / "character.tar.gz", home)
        prefs = preferences(home)
        if prefs["enabled"]:
            require("secrets/openai.key" in shared and
                    (target / "config/secrets/openai.key").stat().st_size, "Missing voice credential")
        print("Verified weights:", len(resources["weights"]), "preferences:", prefs)
    print("Offline rehearsal passed. ARM libraries, services and devices not executed.")


if __name__ == "__main__":
    main()
