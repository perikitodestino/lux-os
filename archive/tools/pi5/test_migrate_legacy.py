"""Regression test for the archived configuration conversion."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "deploy/pi5"))
from migrate_legacy import convert


class LegacyMigration(unittest.TestCase):
    def test_legacy_config(self):
        import tomllib
        old = ('[modules.conversation]\nenabled=true\npico_port="/dev/serial/by-id/robot"\n'
               'whisper_threads=4\n[playback]\nvoice="a"\nlive_volume=0.75\n')
        new = tomllib.loads(convert(old))
        self.assertEqual(new["movement"]["port"], "/dev/serial/by-id/robot")
        self.assertEqual(new["modules"]["conversation"], {"whisper_threads":4})
        self.assertEqual(new["playback"], {"live_volume":0.75})
        with self.assertRaises(RuntimeError):
            convert(old + "[movement]\nport='a'\n")

if __name__ == "__main__":
    unittest.main()
