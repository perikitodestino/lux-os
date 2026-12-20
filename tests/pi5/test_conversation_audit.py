import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from modules.conversation import dialogue, wake
from modules.conversation.detector import Segment


class Audit(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "openai.key").write_text("dummy")
        self.request = self.enterContext(patch.object(dialogue, "request_answer", return_value="OK"))
        self.lux = dialogue.Dialogue(config=self.root, data=self.root)
        for memory in (self.lux.demo, self.lux.real):
            self.addCleanup(memory.db.close)

    def test_long(self):
        for pause in range(1, 6):
            for minutes in (1, 2, 5, 10, 20):
                for follow in (True, False):
                    s = Segment(lambda _: [dict(word="lux", conf=.99, start=.15, end=.56)],
                                follow, pause=lambda: pause * 1000)
                    for i in range(minutes * 1875):
                        self.assertIn(s.feed(bytes(1024), 1), (None, "detected", "speech"))
                    for _ in range((pause * 1000 + 31)//32 - 1):
                        self.assertIsNone(s.feed(bytes(1024), 0))
                    self.assertEqual(s.feed(bytes(1024), 0), "turn")

    def test_timeout(self):
        owner = Mock()
        owner.stop.wait.return_value = False
        with patch.object(wake, "wake_mode", return_value="on"), patch.object(wake, "follow_seconds", return_value=10):
            self.assertFalse(wake.Wake.resume(owner, "timeout", "on", 10))

    def test_forget(self):
        self.lux.reply("recuerda que mi color favorito es verde")
        self.lux.reply("olvida mi deporte favorito")
        self.assertEqual(len(self.lux.real.find("color")), 1)

    def test_change(self):
        self.lux.reply("cambia de tema a música")
        self.lux.reply("recuerda que mi lema es tranquilo, espera, no")
        self.assertFalse(self.lux.real.find("música tranquilo"))

    def test_restore(self):
        self.lux.reply("recuerda que mi color es verde")
        self.lux.reply("corrige mi color a azul")
        self.lux.reply("prueba de historial")
        restored = self.root / "restore"
        restored.mkdir()
        with sqlite3.connect(restored / "dialogo.sqlite3") as dest:
            self.lux.real.db.backup(dest)
        dest.close()
        copy = dialogue.Dialogue(config=self.root, data=restored)
        self.addCleanup(copy.demo.db.close)
        self.addCleanup(copy.real.db.close)
        self.assertIn("azul", copy.reply("qué recuerdas de mi color"))
        self.assertEqual(copy.real.recent()[-1]["said"], "prueba de historial")

    def test_exact(self):
        self.lux.reply("recuerda que mi color es verde")
        for cmd in ("olvida verde", "corrige el verde a azul", "olvida colores", "corrige color a gris"):
            self.lux.reply(cmd)
            self.assertEqual(self.lux.real.exact("mi color")["value"], "verde")
        self.lux.reply("olvida mi color")
        self.assertIsNone(self.lux.real.exact("mi color"))

    def test_partial(self):
        from threading import Event
        with patch.object(wake, "select", return_value=([1], [], [])):
            for sizes in ((512, 512), (1, 1023), (10, 0)):
                source = Mock()
                source.read.side_effect = [bytes(i) for i in sizes]
                self.assertEqual(len(wake.read_frame(source, Event())), sum(sizes))

    def test_busy(self):
        from modules.conversation.input import VoiceInput
        controller = Mock()
        controller.state.return_value = "idle"
        voice = VoiceInput("classic", controller)
        voice.wake = Mock(phase="listening", silent=False)
        self.assertFalse(voice.web("start", "web")["owned"])
        controller.event.assert_not_called()

    def test_noise(self):
        from modules.conversation.service import clean_phrase, FailedAudio
        s = Segment(None, True)
        s.feed(b"", 1)
        self.assertEqual([s.feed(b"", 0) for _ in range(6)][-1], "noise")
        self.assertEqual(s.feed(b"", 1), "speech")
        self.assertEqual(clean_phrase("[ruido] Gracias. (voces)"), "Gracias.")
        slot = FailedAudio()
        slot.keep(b"old")
        slot.keep(b"new")
        self.assertEqual(slot.timer.interval, 300)
        self.assertEqual(slot.take(), b"new")
        self.assertIsNone(slot.take())

    def test_windows(self):
        from modules.conversation.progressive import RATE, window
        data = bytes([8, 1]) * (RATE * 13) + bytes(2 * RATE)
        cuts = []
        while len(data) >= 25 * RATE:
            cut = window(data[:25*RATE])
            self.assertTrue(0 < cut <= 25*RATE)
            cuts.append(cut)
            data = data[cut:]
        self.assertEqual(sum(cuts) + len(data), 28*RATE)

    def test_audio_retry(self):
        from modules.conversation.service import TurnWorker
        from threading import Event
        worker = TurnWorker({}, 4, Event())
        worker.dialogue = self.lux
        worker.capture_factory = Mock()
        clip = Mock(path=self.root / "sample.wav", continuous=True, invoked=False)
        clip.samples.read_bytes.return_value = b"audio"
        with patch("modules.conversation.service.has_voice", return_value=True), patch(
                "modules.conversation.service.speak"), patch.object(
                worker, "recognize", side_effect=[RuntimeError(), "reintenta", "mi historia", RuntimeError()]):
            worker(clip, 0)
            self.request.assert_not_called()
            worker(clip, 0)
            self.assertEqual(self.lux.real.recent()[-1]["said"], "mi historia")
            self.lux.reply("modo pez")
            worker(clip, 0)
            self.assertIsNone(worker.failed_audio.take())

    def test_synthesis_failure_is_announced_and_answer_can_be_retried(self):
        from modules.conversation.service import TurnWorker
        from threading import Event

        worker = TurnWorker({}, 4, Event())
        worker.dialogue = self.lux
        worker.sentences = True
        worker.audio_settings["render"] = Mock(side_effect=OSError("test renderer failure"))
        clip = Mock(path=self.root / "sample.wav", continuous=True, invoked=False)
        with patch("modules.conversation.service.has_voice", return_value=True), patch.object(
                worker, "recognize", return_value="Cuéntame una historia"), patch(
                "modules.conversation.service.synthesize") as warning, patch(
                "modules.conversation.service.play") as play:
            self.assertTrue(worker(clip, 0))

        warning.assert_called_once_with("Se ha cortado mi respuesta. Di reintenta.",
                                        self.root / "delivery-error.wav")
        play.assert_called_once_with(self.root / "delivery-error.wav", volume=.60)
        self.assertFalse(self.lux.real.recent())
        self.assertEqual(self.lux.reply("reintenta"), "OK")
        self.request.assert_called_once()

    def test_all_windows(self):
        for seconds in (5, 10, 15, 20, 30, 45, 60):
            seg = Segment(None, True, seconds)
            for _ in range((seconds * 1000 + 31)//32 - 1):
                self.assertIsNone(seg.feed(b"", 0))
            self.assertEqual(seg.feed(b"", 0), "timeout")

    def test_precise_boundary(self):
        for ticks in (1717, 1718, 1872, 1875, 1878):
            s = Segment(None, True, pause=lambda: 5000)
            events = [s.feed(b"", 1) for _ in range(ticks)]
            events += [s.feed(b"", 0) for _ in range(157)]
            self.assertEqual([x for x in events if x], ["speech", "turn"])

    def test_expiry(self):
        from modules.conversation.service import FailedAudio
        slot = FailedAudio()
        slot.keep(b"old")
        timer = slot.timer
        timer.cancel()
        with patch("threading.current_thread", return_value=timer):
            timer.function()
        self.assertIsNone(slot.take())

    def test_worker_missing(self):
        from modules.listening import recognition as stt
        from unittest.mock import MagicMock
        channel = MagicMock()
        channel.recv.return_value = b""
        engines = stt.Engines(4)
        with patch.object(stt.socket, "socketpair", return_value=(channel, MagicMock())), patch.object(
                stt.subprocess, "Popen"):
            with self.assertRaises(RuntimeError):
                engines.switch("fast")
            self.assertIsNone(engines.name)
            self.assertIsNone(engines.process)

    def test_long_blocks(self):
        from modules.conversation.progressive import ProgressiveCapture, RATE
        pcm = bytes([8, 1]) * (RATE * 60)
        capture = ProgressiveCapture(None, 4)
        self.addCleanup(capture.temp.cleanup)
        capture.samples.write_bytes(pcm)
        capture.stop()
        blocks = []
        def block(data, final=False):
            blocks.append(data)
            capture.parts.append(str(len(blocks)))
        capture.block = block
        text = capture.transcript()
        self.assertEqual(b"".join(blocks), pcm)
        self.assertLessEqual(max(map(len, blocks)), RATE * 25)
        self.assertEqual(text.split(), [str(i+1) for i in range(len(blocks))])

    def test_local_without_key(self):
        (self.root / "openai.key").unlink()
        self.lux.reply("recuerda que mi color es verde")
        self.assertIsNotNone(self.lux.real.exact("mi color"))
        self.assertIsNone(self.lux.demo.exact("mi color"))

    def test_stale(self):
        self.request.side_effect = [OSError(), "bien"]
        with self.assertRaises(OSError):
            self.lux.reply("A")
        self.lux.reply("B")
        self.assertIn("ninguna", self.lux.reply("reintenta"))
        self.assertEqual(self.request.call_count, 2)

    def test_fish(self):
        self.lux.reply("modo pez")
        self.request.side_effect = [OSError(), "bien"]
        with self.assertRaises(OSError):
            self.lux.reply("mi historia")
        self.lux.reply("reintenta")
        self.assertEqual(self.request.call_args.args[3][-1]["content"], "mi historia")
        self.assertFalse(self.lux.real.recent())

    def test_context(self):
        self.lux.reply("recuerda que mi ciudad es Quito")
        self.request.return_value = "Vives en Quito"
        self.lux.reply("mi ciudad")
        self.lux.reply("olvida mi ciudad")
        self.assertFalse(self.lux.real.recent())
        self.lux.reply("recuerda que mi color es azul")
        self.request.return_value = "Es un color azulino"
        self.lux.reply("azulino")
        self.lux.reply("olvida mi color")
        self.assertEqual(len(self.lux.real.recent()), 1)
        self.assertIn("zulu", dialogue.match_context(" ".join(["item"+str(i) for i in range(50)]+["zulu"])))

    def test_replay(self):
        with self.assertRaises(OSError), self.lux.delivery():
            self.lux.reply("historia")
            raise OSError()
        self.assertFalse(self.lux.real.recent())
        copy = dialogue.Dialogue(config=self.root, data=self.root)
        self.addCleanup(copy.real.db.close)
        self.addCleanup(copy.demo.db.close)
        with copy.delivery():
            self.assertEqual(copy.reply("reintenta"), "OK")
        self.assertEqual(self.request.call_count, 1)
        self.assertEqual(len(copy.real.recent()), 1)

    def test_history_budget(self):
        for i in range(9):
            self.lux.reply(str(i) * 5000)
        self.lux.reply("última")
        messages = self.request.call_args.args[3]
        self.assertLessEqual(sum(len(m["content"]) for m in messages[:-1]), 24000)
        self.assertEqual(messages[-1]["content"], "última")

    def test_network_stop(self):
        from threading import Event
        from modules.conversation.streaming import interruptible
        stop = Event()
        unblock = Event()
        def blocked():
            stop.set()
            unblock.wait(2)
            yield b""
        try:
            with self.assertRaises(TimeoutError):
                list(interruptible(blocked(), stop))
        finally:
            unblock.set()

    def test_stale_mode(self):
        from modules.conversation.input import VoiceInput
        controller = Mock()
        controller.state.return_value = "idle"
        voice = VoiceInput("live", controller)
        for expected in (["classic", voice.generation], ["live", "old"]):
            self.assertFalse(voice.web("start", "a", expected)["owned"])
        controller.event.assert_not_called()
        controller.state.side_effect = ["idle"] + ["listening"] * 5
        token = ["live", voice.generation]
        self.assertTrue(voice.web("start", "a", token)["owned"])
        self.assertTrue(voice.web("status", "a")["owned"])
        self.assertFalse(voice.web("cancel", "b", token)["owned"])
        controller.disconnect.assert_not_called()

    @unittest.skipUnless(Path("/proc").exists(), "Linux supervisor")
    def test_repeat_mode(self):
        import main
        config = self.root / "config.toml"
        main.write_preference(config, True)
        with patch.object(main, "effective_mode", side_effect=["classic", "classic", "live"]), patch.object(
                main.subprocess, "run", side_effect=[RuntimeError(), None]) as run:
            with self.assertRaises(RuntimeError):
                main.control_conversation(config, {}, "live")
            main.control_conversation(config, {}, "live")
            self.assertEqual(run.call_count, 2)

    def test_description(self):
        for text in (self.lux.hardware, (dialogue.APP / "live_identity.txt").read_text(encoding="utf8")):
            self.assertIn("ha rodado", text)
            self.assertIn("conectada", text)
        self.assertIn("Whisper", self.lux.hardware)
