from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "deploy/pi5"))
import backup
import layout


class GuardTests(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.root = self.home / "Lux"
        self.enterContext(patch.object(layout, "ROOT", self.root))
        self.enterContext(patch.object(backup, "ROOT", self.root))
        self.name = "20261218-093011-123456abcdef"

    def test_illegal_locations(self):
        for name in ("/tmp/test", "something/../../character", "", "."):
            with self.assertRaises(RuntimeError):
                layout.safe(self.root, name)
        for name in ("../character", "current", "/home/x", "20261218-093011-123456abcdeZ"):
            with self.assertRaises(RuntimeError):
                layout.release(name)
        for text in ("~/.local/share/lux-conversacion/backups", "/home/user/.config/module", "/tmp/file"):
            self.assertRegex(text, layout.LEGACY)

    @unittest.skipUnless(os.name == "posix", "Linux symlink protections")
    def test_links_cannot_redirect(self):
        layout.initialize()
        for name in ("luxos/releases", "tmp/player", "config/secrets"):
            path = self.root / name
            path.rmdir()
            path.symlink_to(self.root / "character")
            with self.assertRaises(RuntimeError):
                layout.initialize()
            path.unlink()
            path.mkdir()
        (self.root / "luxos/current").symlink_to("../character")
        with self.assertRaises(RuntimeError):
            layout.current()

    @unittest.skipUnless(os.name == "posix", "Linux activation")
    def test_only_switch_software(self):
        layout.initialize()
        profile = self.root / "character/profile/profile.txt"
        profile.write_text("test")
        for release in (self.name, self.name.replace("123", "567"), self.name):
            layout.release(release).mkdir(exist_ok=True)
            layout.switch(release)
            self.assertEqual(layout.current(), release)
            self.assertEqual(profile.read_text(), "test")

    def test_detect_tampering_and_unlisted_files(self):
        install = layout.release(self.name)
        for sub in layout.POLICY["release"]:
            (install / sub).mkdir(parents=True)
        for rel in ("pi5/main.py", "tools/maintenance/layout.toml", "web/dist/server/entry.mjs",
                    *(f"services/{unit}.service" for unit in layout.UNITS)):
            f = install / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text("test")
        manifest = {"id": self.name, "commit": "123456abcdef" + "0"*28, "files": layout.inventory(install)}
        (install / "manifest.json").write_text(json.dumps(manifest))
        self.assertEqual(layout.check_release(install), manifest)
        (install / "pi5/main.py").write_text("edited")
        with self.assertRaisesRegex(RuntimeError, "Integrity mismatch"):
            layout.check_release(install)
        (install / "pi5/main.py").write_text("test")
        (install / "web/extra").write_text("experiment")
        with self.assertRaisesRegex(RuntimeError, "Integrity mismatch"):
            layout.check_release(install)

    def test_wal_and_refuse_overwrite(self):
        db = self.home / "live.db"
        dest = self.home / "backup.db"
        with closing(sqlite3.connect(db)) as conn:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("CREATE TABLE t(val)")
            conn.execute("INSERT INTO t VALUES (1)")
            conn.commit()
            backup.sqlite_copy(db, dest)
            with self.assertRaises(RuntimeError):
                backup.sqlite_copy(db, dest)
        with closing(sqlite3.connect(dest)) as conn:
            self.assertEqual(conn.execute("SELECT * FROM t").fetchall(), [(1,)])

    def test_retention_limits(self):
        entries = [("a", 0, 60), ("b", 200000, 40), ("c", 210000, 10)]
        for field, value, removed in (("bytes", 20, ["a", "b"]), ("count", 2, ["a"]), ("days", 1, ["a"])):
            rule = dict(count=10, days=30, bytes=1000)
            rule[field] = value
            self.assertEqual(backup.candidates(entries, rule, now=220000)[0], removed)
        self.assertEqual(backup.candidates(entries, {"purge": False}), ([], False))
        self.assertEqual(backup.candidates(entries, dict(count=1, days=0, bytes=1), {"a","b"}), ([], True))
