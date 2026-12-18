import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import Mock, patch
import wave

from modules.conversation.detector import Segment, normalize
from modules.conversation.preference import wake_mode, write_setting
from modules.conversation.input import VoiceInput
from modules.conversation.service import ButtonController
from modules.listening.audio import Capture


class WakeTests(unittest.TestCase):
    def events(self, word="lux", length=12, follow=False, confidence=.99, start=.15):
        segment = Segment(lambda _: [dict(word=word, conf=confidence, start=start, end=.56)], follow)
        events = []
        for p in [0]*8 + [1]*length + [0]*40:
            event = segment.feed(bytes(1024), p)
            if event and event != "speech":
                events.append(event)
                if event != "detected":
                    break
        return events

    def test_candidate_level_bounds(self):
        from array import array
        self.assertEqual(list(array("h", normalize(array("h", [1, -2]).tobytes()))), [10, -20])
        self.assertEqual(list(array("h", normalize(array("h", [-32768]).tobytes()))), [-26000])
        self.assertEqual(normalize(bytes(64)), bytes(64))

    def test_solo_and_request(self):
        self.assertEqual(self.events(), ["detected", "prompt"])
        self.assertEqual(self.events(length=70), ["detected", "turn"])
        self.assertEqual(self.events(follow=True), ["turn"])

    def test_negatives(self):
        for word in ("luz", "lucas", "[unk]"):
            self.assertEqual(self.events(word), ["similar" if word == "luz" else "other"])
        self.assertEqual(self.events(confidence=.3), ["weak"])
        self.assertEqual(self.events(start=.7), ["late"])

    @unittest.skipUnless(Path("/proc").exists(), "Linux audio backend")
    def test_ignore_open_sink_after_prompt(self):
        from modules.conversation import wake
        with patch.object(wake.subprocess, "check_output", side_effect=["", "  |-> alsa_output.usb:playback_FL"]):
            self.assertFalse(wake.pipewire_playing())
            wake.pipewire_playing.until = 0
            self.assertTrue(wake.pipewire_playing())
            wake.pipewire_playing.until = 0

    def test_follow_timeout(self):
        s = Segment(None, True)
        self.assertEqual([s.feed(b"", 0) for _ in range(188)].count("timeout"), 1)

    def test_manual_preemption(self):
        clip = Mock()
        clip.process.poll.return_value = None
        controller = ButtonController("mic", Mock(), lambda _: clip)
        voice = VoiceInput("classic", controller)
        voice.wake = Mock(phase="waiting", silent=False)
        self.assertTrue(voice.web("start", "web")["owned"])
        voice.wake.release.assert_called_once()

    def test_existing_pcm_does_not_open_mic(self):
        clip = Capture(None)
        try:
            clip.samples.write_bytes(bytes(32000))
            clip.stop()
            with wave.open(str(clip.path)) as wav:
                self.assertEqual(wav.getnframes(), 16000)
        finally:
            clip.temp.cleanup()

    def test_preference(self):
        with TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.assertEqual(wake_mode(directory), "off")
            for mode in ("on", "test", "off", "invalid"):
                write_setting(directory / "wake", mode)
                self.assertEqual(wake_mode(directory), "off" if mode == "invalid" else mode)
