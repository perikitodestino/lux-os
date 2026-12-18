from concurrent.futures import ThreadPoolExecutor
import logging
from pathlib import Path
import re
import subprocess
import time
import wave

from modules.listening.audio import Capture, has_voice, transcribe
from modules.playback.audio import speak, speech_options, selected_voice
from .resident import resident

from .dialogue import Dialogue
from .input import run_input


LOG = logging.getLogger("lux.conversacion")


class TurnWorker:
    def __init__(self, audio_settings, whisper_threads, stop):
        self.dialogue = None
        self.audio_settings = speech_options(audio_settings)
        self.whisper_threads = whisper_threads
        self.stop = stop

    def __call__(self, capture, released_at):
        try:
            capture.stop()
            if self.stop.is_set():
                return
            if not has_voice(capture.path):
                LOG.info("Pulsación sin audio suficiente")
                return
            phrase = transcribe(capture.path, self.whisper_threads)
            if self.stop.is_set() or not phrase or re.fullmatch(r"[\[(].*[\])]", phrase):
                return

            start = time.monotonic()
            try:
                if self.dialogue is None:
                    self.dialogue = Dialogue()
                answer = self.dialogue.reply(phrase)
                LOG.info("Diálogo %.2f s", time.monotonic() - start)
            except Exception as error:
                LOG.warning("Diálogo fallido: %s", error)
                answer = "No he podido pedir una respuesta. Puedes decir reintenta."
            if self.stop.is_set():
                return
            try:
                speak(answer, capture.path.parent, released_at, **self.audio_settings)
            except subprocess.TimeoutExpired as error:
                program = Path(error.cmd[0]).name
                raise RuntimeError(f"{program} superó su plazo de {error.timeout:.1f} s") from None
            except (subprocess.SubprocessError, OSError, EOFError, wave.Error):
                raise RuntimeError("Falló la síntesis o la salida de audio") from None
        finally:
            capture.temp.cleanup()


class ButtonController:
    """One running capture or one turn. A discarded press never starts later."""

    def __init__(self, audio_device, submit, capture_factory=Capture):
        self.audio_device = audio_device
        self.submit = submit
        self.capture_factory = capture_factory
        self.previous = None
        self.active_sequence = None
        self.capture = None
        self.turn = None
        self.error = None

    def state(self):
        if self.capture:
            if self.capture.process.poll() is None:
                return "recording" if self.capture.ready() else "starting"
            self.error = "No se pudo grabar con el micrófono de Lux."
            try:
                self.disconnect()
            except RuntimeError as error:
                LOG.warning("Error de captura: %s", error)
        return "processing" if self.turn is not None else "idle"

    def disconnect(self):
        self.previous = None
        if self.capture:
            capture, self.capture = self.capture, None
            self.active_sequence = None
            capture.cleanup()

    def completed(self):
        if self.turn is not None and self.turn.done():
            turn, self.turn = self.turn, None
            try:
                turn.result()
            except Exception:
                self.error = "No se pudo completar el turno."
                LOG.exception("Falló el turno")
            LOG.info("Lux en espera")

    def event(self, sequence, pressed):
        previous, self.previous = self.previous, (sequence, pressed)
        if previous is None:
            return False
        if self.capture is not None:
            if pressed and self.active_sequence != sequence:
                self.disconnect()
                self.previous = (sequence, pressed)
                return False
            if not pressed:
                capture, self.capture = self.capture, None
                self.active_sequence = None
                self.turn = self.submit(capture, time.monotonic())
                LOG.info("Botón suelto. Procesando turno.")
                return False
            if self.capture.process.poll() is not None:
                self.disconnect()
                self.previous = (sequence, pressed)
                return False
            return self.capture.ready()
        if pressed and not previous[1] and self.turn is None:
            self.error = None
            self.capture = self.capture_factory(self.audio_device)
            self.active_sequence = sequence
            LOG.info("Grabación iniciada (%s)", sequence)
        elif pressed and not previous[1]:
            LOG.info("Pulsación descartada durante el turno (%s)", sequence)
        return False


def run(settings, config, stop):
    audio_device = settings.get("audio_device", "plughw:CARD=Device,DEV=0")
    def selection():
        return selected_voice(config.get("playback", {}).get("voice", "es_ES-sharvard-medium"))

    with resident(selection) as render, ThreadPoolExecutor(max_workers=1) as pool:
        worker = TurnWorker(config.get("playback", {}), settings.get("whisper_threads", 4), stop)
        worker.audio_settings["render"] = render
        controller = ButtonController(audio_device, lambda clip, at: pool.submit(worker, clip, at))
        run_input("classic", controller, settings.get("pico_port"), stop)
