import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from modules.listening import recognition as stt


class Recognition(unittest.TestCase):
    def test_preference(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(stt, "CONVERSATION", Path(temp)):
            self.assertEqual(stt.selected(), "base")
            for key in ("base", "q8", "hitz8", "fast", "surus"):
                (Path(temp) / "stt").write_text(key + "\n")
                self.assertEqual(stt.selected(), key)
            (Path(temp) / "stt").write_text("../unexpected")
            with self.assertRaises(ValueError):
                stt.selected()

    def test_unload(self):
        with stt.Engines(4) as engines, patch.object(stt.subprocess, "Popen") as start:
            with engines.lock, patch.object(stt.socket, "socketpair") as pair:
                channel = unittest.mock.MagicMock()
                channel.recv.return_value = b"ready\n"
                pair.return_value = channel, unittest.mock.MagicMock()
                engines.switch("surus")
                engines.switch("q8")
                start.return_value.kill.assert_called_once()
                self.assertIsNone(engines.channel)
