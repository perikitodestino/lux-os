"""Build a verified, private recovery tree. Never write into the installed Lux directories."""

import argparse
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import sqlite3
import tarfile
import tempfile

# Capabilities expected for the December 2026 installation.
REQUIRED_CONFIG = {"config.toml", "secrets/openai.key", "secrets/pico-link.json",
                   "secrets/govee.json", "sensors/claps.json"}
PROFILE = "Lux/character/profile/profile.txt"
PRIMARY = "Lux/character/memory/dialogo.sqlite3"
LOCK = "conversation/control.lock"


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def files(directory):
    require(directory.is_dir() and directory.resolve() == directory, "Invalid source directory")
    result = {}
    for item in directory.rglob("*"):
        require(not item.is_symlink() and item.resolve() == item, "Unexpected link")
        if not item.is_dir():
            require(item.is_file(), "Expected an ordinary file")
            result[item.relative_to(directory).as_posix()] = digest(item)
    return result


def check_config(directory, shared):
    actual = files(directory)
    require(actual.pop("backup.json", None), "Missing configuration manifest")
    expected = json.loads((directory / "backup.json").read_text(encoding="utf-8"))
    require(actual == expected, "Configuration inventory mismatch")
    missing = REQUIRED_CONFIG - actual.keys()
    require(not missing, f"Incomplete configuration: {sorted(missing)}")
    require(all((directory / name).stat().st_size for name in REQUIRED_CONFIG),
            "Empty required configuration file")
    keys = set(shared) | {k for k in actual if k.startswith("conversation/")}
    for key in keys - {LOCK}:
        require(actual.get(key) == shared.get(key), f"State and configuration disagree: {key}")
    return actual


def write_file(root, name, source):
    path = PurePosixPath(name)
    require(path.parts and not path.is_absolute() and ".." not in path.parts
            and str(path) == name and not set(name) & {":", "\\"}, "Unexpected archive path")
    target = root / name
    require(root.resolve() == root and target.resolve() == target, "Unexpected link in destination")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as out:
        shutil.copyfileobj(source, out, length=1024 * 1024)


def check_database(path):
    require(path.stat().st_size > 0, "Empty database")
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        require(db.execute("PRAGMA integrity_check").fetchall() == [("ok",)], "Database integrity")
        require(db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='turns'").fetchone(),
                "Missing conversation schema")


def read_state(archive, expected, output):
    require(expected["format"] == 2 and expected["scope"] == "state", "Expected a state v2 backup")
    wanted = set(expected["sqlite"])
    require(PRIMARY in wanted and all(re.fullmatch(r"Lux/character/memory/dialogo[\w-]*\.sqlite3", name)
                                     for name in wanted), "Unexpected database paths")
    if expected["profile_present"]:
        wanted.add(PROFILE)
    with tarfile.open(archive, "r|gz") as bundle:
        members = iter(bundle)
        first = next(members)
        require(first.name == "snapshot.json" and first.isfile(), "Missing snapshot manifest")
        with bundle.extractfile(first) as meta:
            manifest = json.load(meta)
        require(all(manifest[k] == expected[k] for k in ("format", "scope", "sqlite", "profile_present")),
                "State manifest mismatch")
        for item in members:
            if item.isdir() or not item.name.startswith(("Lux/config/", "Lux/character/")):
                continue
            require(item.isfile(), "Unexpected state entry")
            if item.name.startswith("Lux/config/"):
                key = item.name.removeprefix("Lux/config/")
                if key == LOCK:
                    continue
                require(key in {"config.toml", "secrets/openai.key"} or key.startswith("conversation/"),
                        "Unexpected configuration in state")
            else:
                require(item.name in wanted, "Unexpected character file")
                wanted.remove(item.name)
            with bundle.extractfile(item) as source:
                write_file(output, item.name.removeprefix("Lux/"), source)
    require(not wanted, "Missing database or profile")
    for name in expected["sqlite"]:
        check_database(output / name.removeprefix("Lux/"))
    shared = files(output / "config")
    require("config.toml" in shared, "Missing TOML")
    return shared


def prepare(archive, manifest, config, destination):
    """Use a fresh sibling, never merge a previous attempt into a new one."""
    require(not destination.exists() and not destination.is_symlink(), "Occupied staging directory")
    require(destination.parent.resolve() == destination.parent, "Invalid staging parent")
    with tempfile.TemporaryDirectory(dir=destination.parent, prefix=".verify-state-") as tmp:
        staged = Path(tmp) / "ready"
        shared = read_state(archive, manifest, staged)
        if config is not None:
            expected = check_config(config, shared)
            expected.pop(LOCK, None)
            for name in expected.keys() - shared.keys():
                with (config / name).open("rb") as source:
                    write_file(staged / "config", name, source)
            require(files(staged / "config") == expected, "Staged configuration mismatch")
        if os.name == "posix":
            for entry in [staged, *staged.rglob("*")]:
                entry.chmod(0o700 if entry.is_dir() else 0o600)
        staged.rename(destination)
    return shared


def compare(prepared, destination):
    """Read back the copy before the first start, including any unexpected files."""
    for name in ("config", "character"):
        source, target = prepared / name, destination / name
        require(files(source) == files(target), f"Recovered {name} mismatch")
        if os.name == "posix":
            for item in [target, *target.rglob("*")]:
                require(not item.stat().st_mode & 0o077, "Destination permissions are not private")
    for database in (destination / "character/memory").glob("*.sqlite3"):
        check_database(database)


def check_destination(root, work, *, empty):
    require(root.resolve() == root and work == root / "tmp/deployment/restore"
            and work.resolve() == work, "Use only the designated recovery workspace")
    current = root / "luxos/current"
    require(not current.exists() and not current.is_symlink() and not (root / ".git").exists(),
            "Existing installation or source tree")
    if empty:
        for folder in ("config", "character"):
            require(not files(root / folder), f"Existing data under {folder}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "compare"))
    args = parser.parse_args()
    require(os.name == "posix", "Use check_recovery.py for a PC rehearsal")
    os.umask(0o077)
    root = Path.home() / "Lux"
    work = Path.cwd()
    check_destination(root, work, empty=args.action == "prepare")
    metadata = work / "state.json"
    archive = work / "state.tar.gz"
    require(not archive.is_symlink() and not metadata.is_symlink(), "Unexpected input link")
    manifest = json.loads(metadata.read_text(encoding="utf-8"))
    require(digest(archive) == manifest["archive_sha256"], "State digest mismatch")
    if args.action == "prepare":
        prepare(archive, manifest, work / "config", work / "ready")
        print("Verified staging tree: ready. Nothing installed.")
    else:
        with tempfile.TemporaryDirectory(dir=work, prefix=".readback-") as tmp:
            verified = Path(tmp) / "ready"
            prepare(archive, manifest, work / "config", verified)
            compare(verified, root)
        print("Recovered databases, profile and configuration match the selected backups.")


if __name__ == "__main__":
    main()
