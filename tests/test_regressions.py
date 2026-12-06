from concurrent.futures import Future
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock
import wave

from modules.conversation.dialogue import Dialogue
from modules.conversation.service import ButtonController
from modules.listening.audio import Capture


class Tests(unittest.TestCase):
    def test_interrupted_alsa_read_preserves_capture(self):
        with TemporaryDirectory() as target:
            capture = Capture.__new__(Capture)
            capture.path = Path(target) / "micro.wav"
            capture.samples = capture.path.with_suffix(".pcm")
            capture.errors = capture.path.with_suffix(".log")
            samples = b"\x00\x01" * 8000
            capture.samples.write_bytes(samples)
            capture.errors.write_text("arecord: pcm_read:2272: read error: Interrupted system call")
            capture.process = Mock()
            capture.process.poll.return_value = None
            capture.process.returncode = 1
            capture.stop()
            with wave.open(str(capture.path)) as clip:
                self.assertEqual(clip.getframerate(), 16000)
                self.assertEqual(clip.readframes(8000), samples)

    def test_press_during_playback_requires_new_press(self):
        class Clip:
            process = SimpleNamespace(poll=lambda: None)

            def ready(self):
                return True

        pending = Future()
        captures = []

        def capture(_device):
            captures.append(Clip())
            return captures[-1]

        controller = ButtonController("prueba", lambda clip, at: pending, capture)
        self.assertFalse(controller.event(0, False))
        self.assertFalse(controller.event(1, True))
        self.assertTrue(controller.event(1, True))
        self.assertFalse(controller.event(1, False))
        self.assertFalse(controller.event(2, True))
        self.assertFalse(controller.event(2, True))
        pending.set_result(None)
        controller.completed()
        self.assertFalse(controller.event(2, True))
        self.assertEqual(len(captures), 1)
        self.assertFalse(controller.event(2, False))
        self.assertFalse(controller.event(3, True))
        self.assertTrue(controller.event(3, True))
        self.assertEqual(len(captures), 2)

    def test_connection_starts_in_disarmed_state(self):
        controller = ButtonController("prueba", None)
        self.assertFalse(controller.event(0, True))
        self.assertFalse(controller.event(0, True))
        self.assertIsNone(controller.capture)
        controller.disconnect()
        self.assertFalse(controller.event(1, True))
        self.assertIsNone(controller.capture)

    def test_conversation_memory_correction_and_fish(self):
        with TemporaryDirectory() as target:
            path = Path(target)
            seen = []

            def simulate(instructions, messages):
                seen.append((instructions, messages))
                return "Respuesta de control."

            lux = Dialogue(path, path, simulate)
            lux.reply("Estas opciones son ruedas normales y orugas.")
            lux.reply("¿Y la otra?")
            self.assertIn("orugas", seen[-1][1][-3]["content"])
            lux.reply("Recuerda que el soporte es metacrilato.")
            lux.reply("Corrige el soporte a metálico.")
            self.assertIn("metálico", lux.reply("¿Qué recuerdas del soporte?"))
            lux.reply("Nueva conversación")
            restarted = Dialogue(path, path, simulate)
            self.assertIn("metálico", restarted.reply("¿Qué recuerdas del soporte?"))
            restarted.reply("Activa el modo pez")
            restarted.reply("Este dato del pez es temporal.")
            restarted.reply("¿Y ahora?")
            self.assertIn("temporal", seen[-1][1][-3]["content"])
            restarted.reply("Sal del modo pez")
            restarted.reply("¿Qué sabes del soporte?")
            self.assertIn("metálico", seen[-1][0])
            self.assertNotIn("metacrilato", seen[-1][0])
            self.assertNotIn("temporal", str(seen[-1]))
            restarted.reply("Olvida el soporte")
            restarted.reply("¿Sabes el soporte?")
            self.assertNotIn("soporte: metálico", seen[-1][0])
            self.assertNotIn("es metálico", str(seen[-1]))

    def test_profile_is_available_only_in_normal_mode(self):
        with TemporaryDirectory() as target:
            path = Path(target)
            profile = "Tu compañero se llama Alex."
            (path / "profile.txt").write_text(profile, encoding="utf-8")
            simulate = Mock(return_value="Respuesta de control.")
            lux = Dialogue(path, path, simulate)

            with closing(lux.real.db), closing(lux.demo.db):
                lux.reply("¿Sabes cómo me llamo?")
                self.assertIn(profile, simulate.call_args.args[0])
                lux.reply("Activa el modo pez")
                lux.reply("¿Sabes cómo me llamo?")
                self.assertNotIn(profile, simulate.call_args.args[0])
                lux.reply("Sal del modo pez")
                lux.reply("¿Sabes cómo me llamo?")
                self.assertIn(profile, simulate.call_args.args[0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
