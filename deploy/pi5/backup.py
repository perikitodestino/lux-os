"""Verified private backups. Retention reports never delete files."""
import sys
sys.dont_write_bytecode = True

from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import sqlite3
import tempfile
import time

from layout import POLICY, ROOT, check_release, current, inventory, lock, require, safe


def sqlite_copy(source, target):
    require(not target.exists() and not target.is_symlink(), "Refusing to overwrite SQLite")
    with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as db:
        with closing(sqlite3.connect(target)) as copy:
            db.backup(copy, pages=128)
            require(copy.execute("PRAGMA integrity_check").fetchall() == [("ok",)], "Corrupt backup")


def snapshot(group):
    require(group in {"config", "character"}, "Unknown backup group")
    parent = safe(ROOT, f"backups/{group}")
    parent.mkdir(exist_ok=True, mode=0o700)
    label = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    with tempfile.TemporaryDirectory(dir=parent) as tmp:
        folder = Path(tmp)
        stage = folder / label
        if group == "config":
            config = safe(ROOT, "config")
            before = inventory(config)
            shutil.copytree(config, stage)
            require(inventory(stage) == before == inventory(config), "Configuration changed during copy")
        else:
            (stage / "memory").mkdir(parents=True)
            data = safe(ROOT, "character/memory")
            for db in data.glob("dialogo*.sqlite3"):
                sqlite_copy(safe(data, db.name), stage / "memory" / db.name)
            require((stage / "memory/dialogo.sqlite3").is_file(), "Missing character database")
            profile = safe(ROOT, "character/profile/profile.txt")
            if profile.is_file():
                shutil.copyfile(profile, stage / "profile.txt")
        (stage / "backup.json").write_text(json.dumps(inventory(stage), sort_keys=True))
        stage.rename(parent / label)
    return label


def candidates(entries, rule, protected=(), now=None):
    """Newest first. If mandatory copies exceed the quota, report, never sacrifice them."""
    now = time.time() if now is None else now
    ordered = sorted(entries, key=lambda row: row[1], reverse=True)
    if not rule.get("purge", True):
        return [], False
    keep = set(protected)
    if ordered:
        keep.add(ordered[0][0])
    total = sum(size for name, _, size in entries if name in keep)
    expired = []
    for name, changed, size in ordered:
        if name in keep:
            continue
        if (len(keep) >= rule["count"] or now - changed > 86400 * rule["days"]
                or total + size > rule["bytes"]):
            expired.append(name)
        else:
            keep.add(name)
            total += size
    return expired[::-1], total > rule["bytes"] or len(keep) > rule["count"]


def report():
    for group, rule in POLICY["retention"].items():
        base = safe(ROOT, "luxos/releases" if group == "releases" else f"backups/{group}")
        if not base.is_dir():
            continue
        folders = list(base.iterdir()) if group == "pico" else [base]
        for folder in folders:
            if folder != base:
                safe(base, folder.name)
            entries = []
            for item in folder.iterdir():
                try:
                    safe(folder, item.name)
                    if group == "releases":
                        check_release(item)
                    else:
                        expected = json.loads(safe(item, "backup.json").read_text())
                        require(expected and inventory(item, {"backup.json"}) == expected, "Unverified")
                    size = sum(p.stat().st_size for p in item.rglob("*") if p.is_file() and not p.is_symlink())
                    entries.append((item.name, item.stat().st_mtime, size))
                except (RuntimeError, ValueError, OSError, KeyError):
                    print("Unverified, retained:", item)
            protected = set()
            if group == "releases":
                active = current()
                protected.add(active)
                # Unchanged services can still have an older working directory.
                for proc in Path("/proc").glob("[0-9]*/cwd"):
                    try:
                        cwd = proc.resolve(strict=True)
                        if cwd.is_relative_to(base):
                            protected.add(cwd.relative_to(base).parts[0])
                    except (OSError, IndexError):
                        pass
                alternatives = [row for row in entries if row[0] != active]
                if alternatives:
                    protected.add(max(alternatives, key=lambda row: row[1])[0])
            expired, over = candidates(entries, rule, protected)
            if group == "character" and len(entries) > rule["count"]:
                print("Character backup target exceeded, retained for manual review")
            print(folder, "verified", len(entries), "bytes", sum(e[2] for e in entries),
                  "review", expired, "protected over limit", over)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=["config", "character", "report"])
    args = parser.parse_args()
    with lock():
        if args.group == "report":
            report()
        else:
            print(snapshot(args.group))
