"""Prove the state recovery step never selects another profile or installs onto a running Lux."""

import io
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tarfile
import tempfile
import unittest

from tools import stage_recovery as stage


class StageTests(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.output = self.home / "ready"
        self.archive = self.home / "state.tar.gz"
        self.config = self.home / "backup"
        self.database = self.home / "fixture.sqlite3"
        db = sqlite3.connect(self.database)
        try:
            db.execute("create table turns (id integer)")
            db.execute("insert into turns values (1)")
            db.commit()
        finally:
            db.close()
        for name in sorted(stage.REQUIRED_CONFIG | {"conversation/control.lock", "conversation/voice"}):
            file = self.config / name
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(name.encode())
        self.refresh()
        self.create_state()

    def refresh(self):
        entries = stage.files(self.config)
        entries.pop("backup.json", None)
        (self.config / "backup.json").write_text(json.dumps(entries))

    def create_state(self, *, profile=True, missing=False, extra=None, path=None):
        database = path or "Lux/character/memory/dialogo.sqlite3"
        self.meta = {"format": 2, "scope": "state", "profile_present": profile, "sqlite": [database]}
        with tarfile.open(self.archive, "w:gz") as bundle:
            def add(name, value):
                member = tarfile.TarInfo(name)
                member.size = len(value)
                bundle.addfile(member, io.BytesIO(value))
            add("snapshot.json", json.dumps(self.meta).encode())
            add(database, self.database.read_bytes())
            if profile and not missing:
                add("Lux/character/profile/profile.txt", b"")
            if extra:
                add(extra, b"wrong")
            for key in ("config.toml", "secrets/openai.key", "conversation/voice"):
                add("Lux/config/" + key, key.encode())
            add("Lux/config/conversation/control.lock", b"ignore")

    def build(self):
        return stage.prepare(self.archive, self.meta, self.config, self.output)

    def test_exact_data_and_configuration(self):
        self.build()
        self.assertEqual((self.output / "character/memory/dialogo.sqlite3").read_bytes(),
                         self.database.read_bytes())
        self.assertEqual((self.output / "character/profile/profile.txt").read_bytes(), b"")
        self.assertTrue((self.output / "config/secrets/govee.json").is_file())
        self.assertFalse((self.output / "config/backup.json").exists())
        self.assertFalse((self.output / "config/conversation/control.lock").exists())
        stage.compare(self.output, self.output)

    def test_absence_declared_and_character_only(self):
        self.create_state(profile=False)
        stage.prepare(self.archive, self.meta, None, self.output)
        self.assertFalse((self.output / "character/profile/profile.txt").exists())
        self.assertFalse((self.output / "config/secrets/pico-link.json").exists())
        self.assertTrue((self.output / "config/conversation/voice").is_file())

    def test_missing_profile_or_unknown_database_fails_closed(self):
        self.create_state(missing=True)
        with self.assertRaises(RuntimeError):
            self.build()
        self.assertFalse(self.output.exists())
        self.create_state(extra="Lux/character/memory/dialogo-backup.sqlite3")
        with self.assertRaises(RuntimeError):
            self.build()
        self.assertFalse(self.output.exists())

    def test_invalid_or_redirected_database(self):
        self.create_state(path="Lux/character/../memory/dialogo.sqlite3")
        with self.assertRaises(RuntimeError):
            self.build()
        self.database.write_bytes(b"invalid sqlite")
        self.create_state()
        with self.assertRaises((RuntimeError, sqlite3.Error)):
            self.build()
        self.assertFalse(self.output.exists())

    def test_refuse_different_configuration(self):
        (self.config / "conversation/voice").write_bytes(b"changed")
        self.refresh()
        with self.assertRaisesRegex(RuntimeError, "disagree"):
            self.build()
        self.assertFalse(self.output.exists())

    def test_existing_directory_untouched(self):
        self.output.mkdir()
        original = self.output / "do-not-change"
        original.write_bytes(b"keep")
        with self.assertRaises((FileExistsError, RuntimeError)):
            self.build()
        self.assertEqual(original.read_bytes(), b"keep")

    def test_destination_must_be_identical(self):
        self.build()
        target = self.home / "destination"
        shutil.copytree(self.output, target)
        stage.compare(self.output, target)
        (target / "character/profile/profile.txt").write_bytes(b"different")
        with self.assertRaisesRegex(RuntimeError, "mismatch"):
            stage.compare(self.output, target)
        (target / "character/profile/profile.txt").write_bytes(b"")
        (target / "character/memory/dialogo.sqlite3-wal").touch()
        with self.assertRaisesRegex(RuntimeError, "mismatch"):
            stage.compare(self.output, target)

    def test_refuse_nonempty_and_linked_data(self):
        root = self.home / "Lux"
        work = root / "tmp/deployment/restore"
        work.mkdir(parents=True)
        for folder in ("config", "character"):
            (root / folder).mkdir()
        stage.check_destination(root, work, empty=True)
        (root / "config/prior.toml").write_text("private")
        with self.assertRaisesRegex(RuntimeError, "Existing data"):
            stage.check_destination(root, work, empty=True)
        if os.name == "posix":
            (root / "character/nested").symlink_to(self.config)
            with self.assertRaisesRegex(RuntimeError, "link"):
                stage.files(root / "character")

    @unittest.skipUnless(os.name == "posix", "Linux-only CLI on a disposable home")
    def test_posix_restore_procedure(self):
        root = self.home / "Lux"
        work = root / "tmp/deployment/restore"
        work.mkdir(parents=True)
        for folder in ("config/conversation", "config/secrets", "config/movement",
                       "config/sensors", "character/memory", "character/profile"):
            (root / folder).mkdir(parents=True)
            (root / folder).chmod(0o700)
        shutil.copyfile(self.archive, work / "state.tar.gz")
        shutil.copytree(self.config, work / "config")
        shutil.copyfile(stage.__file__, work / "stage_recovery.py")
        self.meta["archive_sha256"] = stage.digest(self.archive)
        (work / "state.json").write_text(json.dumps(self.meta))

        def run(action, success=True):
            cmd = [sys.executable, "-IB", "stage_recovery.py", action]
            result = subprocess.run(cmd, cwd=work, capture_output=True, text=True,
                                    env=dict(os.environ, HOME=str(self.home)))
            self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)

        run("prepare")
        self.assertFalse(any((root / "character/memory").iterdir()))
        subprocess.run(["cp", "-an", "ready/character", "ready/config", str(root)],
                       cwd=work, check=True)
        run("compare")
        run("prepare", success=False)
        voice = root / "config/conversation/voice"
        voice.chmod(0o644)
        run("compare", success=False)
        voice.chmod(0o600)
        voice.write_bytes(b"modified")
        run("compare", success=False)
        self.assertEqual(voice.read_bytes(), b"modified")

    def test_refuse_a_booted_installation(self):
        root = self.home / "Lux"
        work = root / "tmp/deployment/restore"
        work.mkdir(parents=True)
        (root / "luxos/current").mkdir(parents=True)
        with self.assertRaisesRegex(RuntimeError, "installation"):
            stage.check_destination(root, work, empty=True)
        with self.assertRaises(RuntimeError):
            stage.check_destination(root, self.home, empty=True)


if __name__ == "__main__":
    unittest.main()
