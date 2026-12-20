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

    def test_wake_then_pause_then_request_keeps_one_capture(self):
        for milliseconds in (1000, 2000, 3000, 4000, 5000):
            limit = (milliseconds + 31) // 32
            for frames in (18, 180, 1250, 3750):
                for gap in (0, 21, limit - 1):
                    with self.subTest(pause=milliseconds, speech_frames=frames, gap=gap):
                        segment = Segment(lambda _: [dict(word="lux", conf=.99, start=.15, end=.56)],
                                          False, pause=lambda: milliseconds)
                        feed = lambda levels: [segment.feed(bytes(1024), p) for p in levels]
                        events = feed([0] * 8 + [1] * 12 + [0] * gap + [1] * frames)
                        self.assertNotIn("prompt", events)
                        self.assertNotIn("turn", events)
                        events.extend(feed([0] * limit))
                        self.assertEqual([x for x in events if x], ["speech", "detected", "turn"])

    def test_wake_only_waits_for_configured_pause(self):
        for ms in (1000, 2000, 3000, 4000, 5000):
            segment = Segment(lambda _: [dict(word="lux", conf=.99, start=.15, end=.56)],
                              False, pause=lambda: ms)
            for level in [0] * 8 + [1] * 12:
                segment.feed(bytes(1024), level)
            limit = (ms + 31) // 32
            events = [segment.feed(bytes(1024), 0) for _ in range(limit)]
            self.assertNotIn("prompt", events[:-1])
            self.assertEqual(events[-1], "prompt")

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

    def test_speech_pause(self):
        from modules.conversation.preference import pause_ms
        with TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.assertEqual(pause_ms(directory), 1000)
            for ms, frames in [(1000, 32), (2000, 63),
                               (3000, 94), (4000, 125), (5000, 157)]:
                write_setting(directory / "pause_ms", str(ms))
                segment = Segment(None, True, pause=lambda: pause_ms(directory))
                segment.feed(b"", 1)
                segment.feed(b"", 1)  # Sustained speech rather than a single noise frame.
                write_setting(directory / "pause_ms", "930")
                self.assertEqual(pause_ms(directory), 1000)
                for _ in range(frames - 1):
                    self.assertIsNone(segment.feed(b"", 0))
                segment.feed(b"", 1)
                for _ in range(frames - 1):
                    self.assertIsNone(segment.feed(b"", 0))
                self.assertEqual(segment.feed(b"", 0), "turn")

    def test_conversation_window(self):
        segment = Segment(None, True, 15)
        for _ in range(468):
            self.assertIsNone(segment.feed(b"", 0))
        self.assertEqual(segment.feed(b"", 0), "timeout")
        segment.reset()
        for _ in range(467):
            segment.feed(b"", 0)
        self.assertEqual(segment.feed(b"", 1), "speech")
        for _ in range(80):
            self.assertIsNone(segment.feed(b"", 1))

    def test_farewell(self):
        from modules.conversation.service import farewell
        for line in ("¡Hasta luego, Lux!", "Adiós.", "Terminamos", "Lux, hasta mañana"):
            self.assertTrue(farewell(line))
        for line in ("No terminamos", "¿Cómo se dice hasta luego en inglés?", "Dime adiós en francés"):
            self.assertFalse(farewell(line))

    def test_resume_only_successful_voice_turns(self):
        from concurrent.futures import Future
        from threading import Event
        from modules.conversation import wake
        with TemporaryDirectory() as tmp, patch.object(wake, "CONVERSATION", Path(tmp)), patch.object(wake, "playing", return_value=False):
            write_setting(Path(tmp) / "wake", "on")
            write_setting(Path(tmp) / "follow", "15")
            thread = wake.Wake(VoiceInput("classic", ButtonController("mic", Mock())), Event())
            for result in (True, False, None):
                turn = Future()
                turn.set_result(result)
                self.assertEqual(thread.resume(turn, "on", 15), result is True)
            write_setting(Path(tmp) / "follow", "0")
            turn = Future()
            turn.set_result(True)
            self.assertFalse(thread.resume(turn, "on", 15))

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
