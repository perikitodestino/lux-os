"""Build from a PC package, activate a complete version or switch back to a checked one."""
import sys
sys.dont_write_bytecode = True

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import shutil
import subprocess

from audit import installed, links
from backup import snapshot
from layout import (ROOT, SYSTEM, UNITS, check_release, current, inventory, lock, release,
                    require, safe, switch)
from verify import data, health, idle, preferences, runtime, services, systemctl


def prepare(revision, *, check_only=False):
    require(re.fullmatch(r"[a-f0-9]{40}", revision), "Commit required")
    require(Path.cwd().parent == safe(ROOT, "tmp/deployment") and Path.cwd().name.startswith("source-"),
            "Builds require a managed source workspace")
    require(shutil.disk_usage(ROOT).free > 1_500_000_000, "Insufficient build space")
    name = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-") + revision[:12]
    dest = release(name)
    require(not dest.exists(), "Duplicate release")
    hashes = inventory(Path.cwd())
    subprocess.run(["bash", "deploy/pi5/stage.sh"], check=True)
    artifact = safe(Path.cwd(), "artifact")
    runtime(artifact)
    versions = {"id": name, "commit": revision, "sources": hashes, "files": inventory(artifact)}
    (artifact / "manifest.json").write_text(json.dumps(versions, sort_keys=True, indent=1) + "\n")
    artifact.rename(artifact.parent / name)
    check_release(artifact.parent / name)
    if check_only:
        print("Build and integrity checks passed")
        return
    (artifact.parent / name).rename(dest)
    print("Prepared:", name, flush=True)
    return name


def install_links():
    """Only during a fresh installation or guarded legacy migration."""
    for link, ref in links().items():
        require(ref.exists(), f"Missing target: {ref}")
        require(not link.is_symlink() and not link.exists(), f"Occupied link: {link}")
        require(link.parent.resolve() == link.parent, f"Unexpected link parent: {link}")
    for link, ref in links().items():
        link.parent.mkdir(parents=True, exist_ok=True)
        link.symlink_to(ref)


def affected(before, after):
    changes = {p for p in before.keys() | after.keys() if before.get(p) != after.get(p)}
    units = {u for u in UNITS if f"services/{u}.service" in changes}
    for path in changes:
        if path.startswith("web/"):
            units.add("lux-web")
        elif path.startswith(("tools/pico/", "pi5/modules/movement/")):
            units.add("lux-drive")
        elif path.startswith("pi5/modules/sensors/"):
            units.add("lux-os")
        elif path.startswith("pi5/modules/vision/"):
            units.add("lux-web")
        elif path.startswith(("pi5/modules/conversation/", "pi5/modules/listening/", "pi5/modules/playback/")):
            units.add("lux-voice")
        elif path.startswith("pi5/"):
            units.update(UNITS)
    return units


def manage(command, names):
    if names:
        systemctl(command, *sorted(names))


def activate(name):
    old = current()
    require(old and name != old, "An existing installation and a different release are required")
    findings = list(installed())
    require(not findings, f"Audit failed: {findings[:5]}")
    before = check_release(release(old))
    after = check_release(release(name))
    runtime(release(name))
    prefs = data()
    expected = services()
    require(not expected["lux-voice"][0] or prefs["enabled"], "Voice does not match preferences")
    changed = affected(before["files"], after["files"])
    active = {u for u in changed if expected[u][0]}
    snapshot("config")
    if (ROOT / "character/memory/dialogo.sqlite3").is_file():
        snapshot("character")
    idle(expected, changed)
    require(services() == expected and data() == prefs, "Preferences changed, retry")
    try:
        manage("stop", active)
        switch(name)
        systemctl("daemon-reload")
        manage("start", active)
        health(expected, prefs)
        require(current() == name and not list(installed()), "Post-deploy audit failed")
        require(data() == prefs, "Post-deploy preference mismatch")
    except BaseException:
        print("Activation failed. Returning to", old, flush=True)
        manage("stop", active)
        switch(old)
        systemctl("daemon-reload")
        if not preferences()["enabled"]:
            active.discard("lux-voice")
        manage("start", active)
        health(expected, prefs)
        raise
    print("Active:", name, "restarted:", sorted(active), flush=True)


def first(name):
    require(current() is None, "Already installed")
    require(not any((SYSTEM / (u+".service")).exists() for u in UNITS), "Existing units need migration")
    check_release(release(name))
    runtime(release(name))
    data()
    for path in links():
        require(not path.exists() and not path.is_symlink(), f"Occupied link: {path}")
    switch(name)
    try:
        install_links()
        systemctl("daemon-reload")
        require(not list(installed()), "First installation audit failed")
    except BaseException:
        for path, target in links().items():
            if path.is_symlink() and path.readlink() == target:
                path.unlink()
        (ROOT / "luxos/current").unlink()
        systemctl("daemon-reload")
        raise
    print("Installed without enabling services. Review settings and enable selected units.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["check", "prepare", "deploy", "activate", "rollback", "first"])
    parser.add_argument("value", help="commit for prepare/deploy, release id otherwise")
    args = parser.parse_args()
    with lock():
        name = args.value
        if args.action == "check":
            return prepare(name, check_only=True)
        if args.action in {"deploy", "prepare"}:
            name = prepare(name)
        if args.action == "first":
            first(name)
        elif args.action != "prepare":
            activate(name)


if __name__ == "__main__":
    main()
