import io
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch, Mock
import wave

from modules.conversation.dialogue import Dialogue
from modules.conversation.service import TurnWorker
from modules.conversation.streaming import Speech, split
from modules.conversation.progressive import boundary, RATE


def response(*items):
    return io.BytesIO(b"".join(b"data: " + json.dumps(item, ensure_ascii=False).encode() + b"\r\n\r\n" for item in items))


def delta(text):
    return {"type": "response.output_text.delta", "delta": text}


def complete(text):
    return {"type": "response.completed", "response": {"status": "completed", "output": [
        {"type": "message", "content": [{"type": "output_text", "text": text}]}]}}


class Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "openai.key").write_text("fake")
        self.dialogue = Dialogue(self.root, self.root)
        for store in [self.dialogue.real, self.dialogue.demo]:
            self.addCleanup(store.db.close)
        self.pieces = []
        self.ready = threading.Event()
        self.output = Mock()
        writer = patch.object(Speech, "write", side_effect=lambda *args: self.ready.set())
        writer.start()
        self.addCleanup(writer.stop)
        self.output.wait.return_value = 0
        self.sink = Mock(return_value=self.output)

    def render(self, text, path, voice):
        self.pieces.append(text)
        with wave.open(str(path), "wb") as w:
            w.setparams((1,2,16000,0,"NONE","not compressed"))
            w.writeframes(bytes(1600))

    def speech(self):
        return Speech(self.root, 0, threading.Event(), self.render, sink=self.sink)

    def test_before_completion(self):
        def source():
            yield from response(delta("¿Qué tal? "), delta("Hola"))
            self.assertTrue(self.ready.wait(2))
            yield from response(delta(" Lux."), complete("¿Qué tal? Hola Lux."))
        from contextlib import nullcontext
        with patch("urllib.request.urlopen", return_value=nullcontext(source())), self.speech() as s:
            s.finish(self.dialogue.reply("Hola", speech=s))
        self.assertEqual(self.pieces, ["¿Qué tal?", "Hola Lux."])
        self.assertEqual(self.sink.call_count, 1)
        self.assertEqual(len(self.dialogue.real.recent()), 1)
        self.assertEqual(self.dialogue.real.recent()[0]["answer"], "¿Qué tal? Hola Lux.")

    def test_no_retry_after_partial(self):
        incomplete = {"type":"response.incomplete","response":{"status":"incomplete",
                       "incomplete_details":{"reason":"max_output_tokens"}}}
        with patch("urllib.request.urlopen", return_value=response(delta("Uno. Dos"), incomplete)) as send:
            with self.speech() as s:
                with self.assertRaises(RuntimeError):
                    self.dialogue.reply("Historia", speech=s)
        self.assertEqual(send.call_count, 1)
        self.assertEqual(self.dialogue.real.recent(), [])
        self.assertEqual(self.dialogue.real.pending()["said"], "Historia")

    def test_local_and_fish(self):
        with patch("urllib.request.urlopen", return_value=response(complete("Hola"))) as send:
            with self.speech() as s:
                s.finish(self.dialogue.reply("modo pez", speech=s))
            with self.speech() as s:
                s.finish(self.dialogue.reply("Hola", speech=s))
        self.assertEqual(send.call_count, 1)
        self.assertEqual(self.pieces, ["Modo pez activado.", "Hola"])
        self.assertFalse(self.dialogue.real.recent())

    def test_retry_before_any_phrase(self):
        partial = {"type":"response.incomplete","response":{"status":"incomplete",
                   "incomplete_details":{"reason":"max_output_tokens"}}}
        streams = [response(delta("Descartar"), partial), response(delta("Ahora sí."), complete("Ahora sí."))]
        with patch("urllib.request.urlopen", side_effect=streams) as send, self.speech() as s:
            s.finish(self.dialogue.reply("Cuéntame algo", speech=s))
        self.assertEqual(send.call_count, 2)
        self.assertEqual(self.pieces, ["Ahora sí."])
        self.assertEqual(len(self.dialogue.real.recent()), 1)

    def test_worker_end_to_end(self):
        worker = TurnWorker({}, 4, threading.Event())
        worker.audio_settings.update(render=self.render, sink=self.sink)
        worker.dialogue = self.dialogue
        worker.stream = worker.sentences = True
        capture = Mock(path=self.root / "sample.wav")
        answer = "Primera frase. Segunda frase."
        with (patch("modules.conversation.service.has_voice", return_value=True),
              patch("modules.conversation.service.transcribe", return_value="Pregunta"),
              patch("urllib.request.urlopen", return_value=response(
                  delta("Primera frase. "), delta("Segunda frase."), complete(answer)))):
            worker(capture, 0)
        self.assertEqual(self.pieces, ["Primera frase.", "Segunda frase."])
        self.assertEqual(self.dialogue.real.recent()[0]["answer"], answer)
        capture.temp.cleanup.assert_called_once()

    def test_reconcile(self):
        with self.speech() as s:
            s.feed("De acuerdo. ")
            s.finish("De acuerdo, está bien. Aquí tienes el resto.")
        self.assertEqual(self.pieces, ["De acuerdo.", "está bien. Aquí tienes el resto."])

    def test_failure_after_generation(self):
        worker = TurnWorker({}, 4, threading.Event())
        worker.audio_settings.update(render=Mock(side_effect=RuntimeError("test")), sink=self.sink)
        worker.dialogue = self.dialogue
        worker.stream = worker.sentences = True
        capture = Mock(path=self.root / "sample.wav", continuous=True, invoked=False)
        with (patch("modules.conversation.service.has_voice", return_value=True),
              patch("modules.conversation.service.transcribe", side_effect=["pregunta", "reintenta"]),
              patch("urllib.request.urlopen", return_value=response(complete("Respuesta."))) as send):
            with self.assertRaises(RuntimeError):
                worker(capture, 0)
            self.assertFalse(self.dialogue.real.recent())
            worker.audio_settings["render"] = self.render
            self.assertTrue(worker(capture, 0))
            self.assertEqual(send.call_count, 1)
            self.assertEqual(self.pieces, ["Respuesta."])

    def test_partial_rearms(self):
        worker = TurnWorker({}, 4, threading.Event())
        worker.audio_settings.update(render=self.render, sink=self.sink)
        worker.dialogue = self.dialogue
        worker.stream = worker.sentences = True
        capture = Mock(path=self.root / "sample.wav", continuous=True, invoked=False)
        with (patch("modules.conversation.service.has_voice", return_value=True),
              patch("modules.conversation.service.transcribe", return_value="pregunta"),
              patch("urllib.request.urlopen", return_value=response(delta("Primera frase. Y luego"),
                 {"type":"response.incomplete","response":{"status":"incomplete",
                       "incomplete_details":{"reason":"max_output_tokens"}}})) as send):
            self.assertTrue(worker(capture, 0))
            self.assertEqual(send.call_count, 1)
            self.assertIn("reintenta", self.pieces[-1])
            self.assertFalse(self.dialogue.real.recent())

    def test_cuts(self):
        self.assertEqual(split("El Dr. Ruiz vio 3.14. Luego"), ("El Dr. Ruiz vio 3.14.", "Luego"))
        voice = b"\x00\x10" * (RATE*6)
        self.assertFalse(boundary(voice))
        self.assertFalse(boundary(voice + bytes(RATE//4)))
        self.assertGreater(boundary(voice + bytes(RATE)), len(voice))
