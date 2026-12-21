import io
import json
from pathlib import Path
import tempfile
import unittest

from tools import check_recovery as recovery
from tools import stage_recovery as stage


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.root = self.home / "Lux"
        self.config = self.home / "config-copy"
        for path in stage.REQUIRED_CONFIG:
            target = self.config / path
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(b"test")
        self.shared = {"config.toml": recovery.digest(self.config / "config.toml")}
        self.save_manifest()

    def save_manifest(self):
        (self.config / "backup.json").write_text(json.dumps(
            {k: v for k, v in stage.files(self.config).items() if k != "backup.json"}))

    def test_external_config_integrity_and_state_overlap(self):
        stage.check_config(self.config, self.shared)
        (self.config / "config.toml").write_bytes(b"other")
        with self.assertRaisesRegex(RuntimeError, "inventory"):
            stage.check_config(self.config, self.shared)
        self.save_manifest()
        with self.assertRaisesRegex(RuntimeError, "disagree"):
            stage.check_config(self.config, self.shared)

    def test_partial_configuration_is_not_an_integral_backup(self):
        (self.config / "secrets/pico-link.json").unlink()
        self.save_manifest()
        with self.assertRaisesRegex(RuntimeError, "pico-link"):
            stage.check_config(self.config, self.shared)

    def test_missing_lfs_object(self):
        archive = self.home / "character.tar.gz"
        archive.write_text("version https://git-lfs.github.com/spec/v1\n")
        (self.home / "verification.json").write_text(json.dumps({
            "archive_bytes": 1000000, "archive_sha256": "0"*64}))
        with self.assertRaisesRegex(RuntimeError, "LFS"):
            recovery.verified(self.home, "full")

    def test_only_accept_installed_voice_after_catalog(self):
        settings = self.root / "config/conversation"
        settings.mkdir(parents=True)
        (settings / "stt").write_text("hitz8")
        (settings / "voice").write_text("pocket/lola")
        (settings / "pause_ms").write_text("5000")
        with self.assertRaisesRegex(RuntimeError, "missing voice catalog"):
            recovery.preferences(self.home)
        catalog = self.root / "models/tts-v1/catalog.json"
        catalog.parent.mkdir(parents=True)
        catalog.write_text(json.dumps({"voices": {"pocket/lola": []}}))
        prefs = recovery.preferences(self.home)
        self.assertEqual((prefs["voice"], prefs["stt"], prefs["pauseMs"], prefs["follow"]),
                         ("pocket/lola", "hitz8", 5000, 0))

    def test_missing_or_damaged_stt_model(self):
        _, name = (recovery.DEPLOY / "stt.sha256").read_text().splitlines()[0].split()
        with self.assertRaisesRegex(RuntimeError, "STT"):
            recovery.check_stt(self.root)
        target = self.root / name
        target.parent.mkdir(parents=True)
        target.write_bytes(b"damaged")
        with self.assertRaisesRegex(RuntimeError, "STT"):
            recovery.check_stt(self.root)

    def test_no_unknown_files_or_misaligned_directories(self):
        for name in ("../../test", "/home/user", "a/../b", "foo\\bar", "a:b", "a//b"):
            with self.subTest(name=name), self.assertRaises(RuntimeError):
                recovery.write_file(self.root, name, io.BytesIO())
        recovery.write_file(self.root, "models/a", io.BytesIO(b"first"))
        with self.assertRaises(FileExistsError):
            recovery.write_file(self.root, "models/a", io.BytesIO(b"second"))
        self.assertEqual((self.root / "models/a").read_bytes(), b"first")
