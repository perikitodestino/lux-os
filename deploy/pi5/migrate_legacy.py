"""One-time, opt-in move from the pre-release Pi. Never run as an update."""
import argparse
import json
from pathlib import Path
import shutil
import tempfile
import tomllib

from audit import links, outside
from backup import snapshot, sqlite_copy
from deploy import install_links, manage
from layout import ROOT, check_release, current, digest, lock, release, require, safe, switch
from verify import data, get, health, idle, runtime, services, systemctl

HOME = Path.home()
OLD = HOME / ".config/lux-os"
OLD_VOICE = HOME / ".config/lux-conversacion"
MEMORY = HOME / ".local/share/lux-conversacion"
FILES = {
    "character/profile/profile.txt": OLD_VOICE / "profile.txt",
    "config/secrets/openai.key": OLD_VOICE / "openai.key",
    "config/secrets/govee.json": OLD / "govee.json",
    "config/secrets/pico-link.json": OLD / "pico-link.json",
    "config/conversation/voice": OLD / "classic-voice",
    "config/conversation/enabled": OLD / "conversation-enabled",
    "config/conversation/mode": OLD / "conversation-mode",
    "config/sensors/claps.json": OLD / "claps.json",
}
if (OLD_VOICE / "model").is_file():
    FILES["config/conversation/model"] = OLD_VOICE / "model"


def convert(text):
    """Keep unknown settings and comments. Only remove the three migrated keys."""
    before = tomllib.loads(text)
    require("movement" not in before, "Review existing movement configuration")
    port = before["modules"]["conversation"].pop("pico_port")
    require(Path(port).parent == Path("/dev/serial/by-id"), "Unverified robot port")
    before["modules"]["conversation"].pop("enabled")
    before["playback"].pop("voice")
    before["movement"] = {"port": port}
    lines = []
    section = None
    for line in text.splitlines():
        if line.strip().startswith("["):
            section = line.strip()
        key = line.partition("=")[0].strip()
        if (section == "[modules.conversation]" and key in {"enabled", "pico_port"}
                or section == "[playback]" and key == "voice"):
            continue
        lines.append(line)
    result = "\n".join(lines).rstrip() + "\n\n[movement]\nport = " + json.dumps(port) + "\n"
    require(tomllib.loads(result) == before, "Settings changed in conversion")
    return result


def import_data(proof):
    require(set(p.name for p in OLD.iterdir()) <=
            {"config.toml", "conversation-control.lock", "transfer.py"} | {p.name for p in FILES.values()},
            "Unreviewed config file")
    require(set(p.name for p in OLD_VOICE.iterdir()) <= {"openai.key", "profile.txt", "model"},
            "Unreviewed conversation file")
    with tempfile.TemporaryDirectory(dir=ROOT / "tmp/deployment") as work:
        sources = dict(FILES)
        config = Path(work) / "config.toml"
        config.write_text(convert((OLD / "config.toml").read_text()))
        sources["config/config.toml"] = config
        for db in MEMORY.glob("dialogo*.sqlite3"):
            dest = Path(work) / db.name
            sqlite_copy(safe(MEMORY, db.name), dest)
            require(digest(dest) == proof.get(db.name), "SQLite changed since verified Windows backup")
            sources["character/memory/" + db.name] = dest
        require("character/memory/dialogo.sqlite3" in sources, "Missing conversation")
        for key in ("profile.txt", "openai.key"):
            require(digest(OLD_VOICE / key) == proof.get(key), "Character backup stale")
        for rel, src in sources.items():
            dest = safe(ROOT, rel)
            if dest.exists():
                require(digest(src) == digest(dest), f"Refusing overwrite: {rel}")
                continue
            with src.open("rb") as old, dest.open("xb") as new:
                shutil.copyfileobj(old, new)
            require(digest(src) == digest(dest), f"Copy mismatch: {rel}")


def migrate(name, proof):
    require(current() is None, "A release is already active")
    check_release(release(name))
    runtime(release(name))
    states = services()
    idle(states)
    old = get("/api/settings/conversation")
    prefs = {"enabled": old["enabled"], "mode": old["mode"], "voice": get("/api/settings/voice")["voice"]}
    active = {u for u in states if states[u][0]}
    require(old["running"] == prefs["enabled"], "Review the existing voice service")
    target = safe(ROOT, f"backups/migration/{name}")
    target.mkdir(parents=True)
    (target / "states.json").write_text(json.dumps(states))
    originals = {}
    refs = links()
    for path in refs:
        require(not path.is_symlink() and path.resolve() == path, f"Review symlink {path}")
        if path.exists():
            copy = target / path.relative_to(HOME)
            copy.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, copy)
            require(digest(copy) == digest(path), "Original mismatch")
            originals[path] = copy
    try:
        manage("stop", active)
        import_data(proof)
        require(data() == prefs, "Effective preferences changed")
        snapshot("config")
        snapshot("character")
        switch(name)
        for path, copy in originals.items():
            require(digest(copy) == digest(path), "Original changed during migration")
            path.unlink()
        install_links()
        systemctl("daemon-reload")
        manage("start", active)
        health(states, prefs)
        require(current() == name and data() == prefs, "Unexpected migration state")
        print("Migration verified, legacy kept for review", name)
    except BaseException:
        print("Reverting service links to the original installation", flush=True)
        manage("stop", active)
        for path, ref in refs.items():
            if path.is_symlink() and path.readlink() == ref:
                path.unlink()
        for path, copy in originals.items():
            if not path.exists():
                shutil.copy2(copy, path)
        if current() == name:
            (ROOT / "luxos/current").unlink()
        systemctl("daemon-reload")
        manage("start", active)
        health(states, prefs)
        raise


def archive(name, reviewed):
    """Move exactly the reviewed paths, retaining the home-relative tree for recovery."""
    require(current() == name and check_release(release(name)), "Unexpected version")
    health(services(), data())
    require(services()["lux-web"][0], "Panel missing")
    roots = set(outside())
    roots.add(HOME / ".local/share/lux-media/test.mp3")
    require({str(p.relative_to(HOME)) for p in roots} == set(reviewed), "Inventory changed, review again")
    target = safe(ROOT, f"backups/migration/{name}")
    require((target / "states.json").is_file(), "Migration record missing")
    moves = []
    for path in sorted(roots):
        rel = path.relative_to(HOME)
        require(path == safe(HOME, rel) and path.exists(), "Invalid legacy path")
        dest = safe(target, rel)
        require(not dest.exists(), "Backup path occupied")
        moves.append((path, dest))
    for item in ("lux-lat.tar", "lux-before-speaker.tgz"):
        path = safe(Path("/tmp"), item)
        if path.exists():
            require(path.is_file() and path.owner() == HOME.owner(), "Unexpected temporary file")
            dest = safe(target, "tmp/" + item)
            require(not dest.exists(), "Temporary backup already present")
            moves.append((path, dest))
    moved = []
    try:
        for path, dest in moves:
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.move(path, dest)
            moved.append((path,dest))
        systemctl("daemon-reload")
        health(services(), data())
        runtime(release(name))
    except BaseException:
        for path, dest in reversed(moved):
            if not path.exists():
                shutil.move(dest, path)
        raise
    print("Archived", len(moved), "legacy paths, no deletions", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["migrate", "archive"])
    parser.add_argument("version")
    parser.add_argument("evidence", type=json.loads)
    args = parser.parse_args()
    with lock():
        (migrate if args.action == "migrate" else archive)(args.version, args.evidence)
