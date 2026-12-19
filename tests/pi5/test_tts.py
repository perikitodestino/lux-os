import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from modules.playback import audio
from modules.conversation.resident import Resident


class SpeechChoices(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.enterContext(patch.multiple(audio, CONVERSATION=self.root, TTS_MODELS=self.root))
        (self.root / "catalog.json").write_text(json.dumps({
            "voices": {"mini/lucia": []}, "notices": {"pico/pablo": []}
        }))

    def test_isolation(self):
        (self.root / "voice").write_text("mini/lucia")
        (self.root / "notice").write_text("pico/pablo")
        with patch.object(audio, "play") as play, patch.object(audio, "synthesize") as synth:
            audio.speak("Dime", self.root, notice=True)
            play.assert_called_once_with(self.root / "pico/pablo-0.wav", volume=.6)
            synth.assert_not_called()
            audio.speak("Dime", self.root)
            synth.assert_called_once_with("Dime", self.root / "respuesta.wav", voice="mini/lucia")

    def test_reject_cross_selection(self):
        (self.root / "voice").write_text("pico/pablo")
        (self.root / "notice").write_text("../test")
        self.assertEqual(audio.selected_voice(), "es_ES-sharvard-medium")
        self.assertEqual(audio.notice_voice(), "auto")
        with self.assertRaises(OSError):
            Resident(None).start("pico/pablo")

    def test_resident_reuses_and_releases(self):
        resident = Resident(None)
        with patch("subprocess.Popen") as popen, patch.object(resident, "expect"):
            popen.return_value.poll.return_value = None
            for key in ("mini/lucia", "mini/lucia", "es_ES-carlfm-x_low"):
                resident.render("Hola", self.root / "clip.wav", voice=key)
                if key == "mini/lucia":
                    scratch = Path(resident.work.name)
                    (scratch / "library.so").touch()
            self.assertFalse(scratch.exists())
            self.assertEqual(popen.call_count, 2)
            popen.return_value.kill.assert_called_once()
            popen.return_value.wait.assert_called_once()
