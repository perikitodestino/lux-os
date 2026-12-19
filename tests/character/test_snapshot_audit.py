import io
import json
import sqlite3
import tarfile
import tempfile
import unittest
from pathlib import Path


class Backup(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_snapshot(self):
        from character.tools import snapshot_pi as sp
        path = self.root / "copy.tar.gz"
        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE stub(x)")
        files = {"snapshot.json": json.dumps(dict(format=2, scope="full", sqlite=[sp.DATABASE])).encode(),
                 sp.DATABASE: db.serialize()}
        db.close()
        for name in (sp.CONFIG_DIR + "/profile.txt", *[sp.VOICE_CODE + "/" + f for f in
                     ("identity.txt", "live_identity.txt", "dialogue.py")],
                     *[sp.ACTIVE + "/" + f for f in ("manifest.json", "pi5/modules/paths.py", "services/lux-voice.service")],
                     "Lux/config/config.toml", "Lux/models/whisper/ggml-base.bin", "Lux/runtime/whisper/bin/whisper-cli",
                     "Lux/runtime/piper/venv/pyvenv.cfg", "Lux/runtime/python/voice/pyvenv.cfg"):
            files[name] = b""
        with tarfile.open(path, "w:gz") as archive:
            for name, value in files.items():
                entry = tarfile.TarInfo(name)
                entry.size = len(value)
                archive.addfile(entry, io.BytesIO(value))
        with self.assertRaises(RuntimeError):
            sp.verify_snapshot(path, self.root)
