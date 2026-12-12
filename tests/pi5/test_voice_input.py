from concurrent.futures import Future
from importlib.util import find_spec
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from modules.conversation.input import VoiceInput
from modules.conversation.service import ButtonController


class VoiceInputTests(unittest.TestCase):
    def setUp(self):
        clip = SimpleNamespace(ready=lambda: True, cleanup=Mock(), process=SimpleNamespace(poll=lambda: None))
        self.capture = Mock(return_value=clip)
        self.turn = Future()
        self.submit = Mock(return_value=self.turn)
        self.voice = VoiceInput("classic", ButtonController("test", self.submit, self.capture))

    def test_browser_can_record_without_pico_and_releases_only_its_turn(self):
        self.assertEqual(self.voice.web("start", "browser")["state"], "recording")
        self.assertFalse(self.voice.web("start", "other")["owned"])
        self.assertEqual(self.voice.web("finish", "other")["state"], "recording")
        self.voice.disconnect()
        self.assertEqual(self.voice.web("finish", "browser")["state"], "processing")
        self.assertEqual(self.voice.web("finish", "browser")["state"], "processing")
        self.submit.assert_called_once()
        self.turn.set_result(None)
        self.assertEqual(self.voice.web("status", "browser")["state"], "idle")

    def test_expired_web_recording_is_discarded_and_held_pico_does_not_take_over(self):
        self.voice.event(0, False)
        self.voice.web("start", "browser")
        self.assertFalse(self.voice.event(1, True))
        with patch("modules.conversation.input.time.monotonic", return_value=self.voice.deadline + 1):
            self.assertEqual(self.voice.web("status", "browser")["state"], "idle")
        self.capture.return_value.cleanup.assert_called_once()
        self.submit.assert_not_called()
        self.assertFalse(self.voice.event(1, True))
        self.voice.event(1, False)
        self.voice.event(2, True)
        self.assertTrue(self.voice.event(2, True))
        self.assertEqual(self.capture.call_count, 2)

    @unittest.skipUnless(find_spec("websockets"), "Install the GPT-Live voice requirements")
    def test_live_session_can_close_from_web_and_timeout_without_pico(self):
        from modules.conversation.live import LiveButton

        session = Future()
        submit = Mock(return_value=session)
        controller = LiveButton(submit)
        voice = VoiceInput("live", controller)
        self.assertEqual(voice.web("start", "browser")["state"], "starting")
        controller.listening.set()
        self.assertEqual(voice.web("keep", "browser")["state"], "listening")
        self.assertEqual(voice.web("finish", "browser")["state"], "closing")
        self.assertTrue(submit.call_args.args[0].is_set())
        session.set_result(None)
        self.assertEqual(voice.web("status", "browser")["state"], "idle")

        submit.return_value = Future()
        voice.web("start", "browser")
        with patch("modules.conversation.input.time.monotonic", return_value=voice.deadline + 1):
            self.assertEqual(voice.web("status", "browser")["state"], "closing")
        self.assertTrue(submit.call_args.args[0].is_set())
