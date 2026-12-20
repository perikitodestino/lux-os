from concurrent.futures import ThreadPoolExecutor
import logging
import threading
from pathlib import Path
import re
import subprocess
import time
import wave

from modules.listening.audio import Capture, has_voice, transcribe
from modules.playback.audio import play, speak, speech_options, selected_voice, synthesize
from .resident import resident
from modules.listening.recognition import Engines, FILES, ResidentCapture, selected
from .progressive import ProgressiveCapture
from .streaming import Speech

from .dialogue import Dialogue
from .input import run_input


LOG = logging.getLogger("lux.conversacion")


def farewell(text):
    words = " ".join(re.findall(r"[^\W_]+", text.casefold()))
    return bool(re.fullmatch(
        r"(?:lu[xz] )?(?:vale |bueno |gracias )?(?:adi[oó]s|hasta luego|hasta pronto|"
        r"hasta mañana|nos vemos|terminamos|fin de la conversaci[oó]n|chao)(?: lu[xz])?", words))


class FailedAudio:
    """One explicit, accepted classic request. No ambient or cancelled clips."""

    def __init__(self):
        self.lock = threading.Lock()
        self.timer = self.audio = None

    def take(self):
        with self.lock:
            if self.timer:
                self.timer.cancel()
            data = self.audio
            self.audio = self.timer = None
            return data

    def keep(self, pcm):
        self.take()
        with self.lock:
            self.audio = pcm
            def expire():
                with self.lock:
                    if self.timer is threading.current_thread():
                        self.audio = self.timer = None
            self.timer = threading.Timer(300, expire)
            self.timer.daemon = True
            self.timer.start()


def clean_phrase(text):
    return re.sub(r"\[[^\]]*\]|\((?:ruido|voces|música|silencio)\)", " ", text or "", flags=re.I).strip()


class TurnWorker:
    def __init__(self, audio_settings, whisper_threads, stop):
        self.failed_audio = FailedAudio()
        self.capture_factory = None
        self.dialogue = None
        self.stream = False
        self.sentences = False
        self.audio_settings = speech_options(audio_settings)
        self.whisper_threads = whisper_threads
        self.stop = stop

    def recognize(self, capture):
        return clean_phrase(capture.transcript() if isinstance(capture, (ProgressiveCapture, ResidentCapture))
                            else transcribe(capture.path, self.whisper_threads))

    def __call__(self, capture, released_at):
        try:
            capture.stop()
            if self.stop.is_set():
                return
            if not has_voice(capture.path):
                LOG.info("Pulsación sin audio suficiente")
                return getattr(capture, "continuous", False) is True
            LOG.info("Captura cerrada +%.3fs", time.monotonic()-released_at)
            previous = None
            retry = None
            try:
                phrase = self.recognize(capture)
                previous = self.failed_audio.take()
                if previous and re.fullmatch(r"(?:lu[xz][, ]+)?reint[eé]nta(?:lo)?[.!?]*", phrase, re.I):
                    retry = self.capture_factory(None)
                    retry.samples.write_bytes(previous)
                    retry.stop()
                    phrase = self.recognize(retry)
                if not phrase:
                    return getattr(capture, "continuous", False) is True
            except Exception:
                if not self.stop.is_set() and not (self.dialogue and self.dialogue.fish):
                    self.failed_audio.keep(previous if retry else capture.samples.read_bytes())
                    if self.dialogue:
                        self.dialogue.retry_id = None
                LOG.warning("No se pudo transcribir el turno")
                if not self.stop.is_set():
                    notice = "Repite la frase." if self.dialogue and self.dialogue.fish else "Puedes decir reintenta."
                    speak("No he podido transcribirlo. " + notice, capture.path.parent, **self.audio_settings)
                    return getattr(capture, "continuous", False) is True
                return
            finally:
                previous = None
                if retry:
                    retry.temp.cleanup()
            if getattr(capture, "invoked", False) and phrase:
                phrase = re.sub(r"(?i)^[¿¡ ]*lu[xz]\b[ ,.!:;?…-]*", "", phrase).strip()
            LOG.info("Texto definitivo +%.3fs", time.monotonic()-released_at)
            if self.stop.is_set() or not phrase or re.fullmatch(r"\([^()]*\)", phrase):
                return

            continuing = getattr(capture, "continuous", False) is True
            if continuing and farewell(phrase):
                speak("Hasta luego.", capture.path.parent, notice=True, **self.audio_settings)
                return False
            if self.dialogue is None:
                self.dialogue = Dialogue()
            if self.sentences:
                speech = Speech(capture.path.parent, released_at, self.stop, **self.audio_settings)
                try:
                    with self.dialogue.delivery(speech), speech:
                        try:
                            answer = self.dialogue.reply(phrase, speech=speech if self.stream else None)
                            LOG.info("Diálogo completo +%.3fs", time.monotonic()-released_at)
                        except Exception as error:
                            LOG.warning("Diálogo interrumpido (%s), parcial=%s", type(error).__name__, speech.started)
                            if speech.started:
                                message = "Puedes decir reintenta." if continuing else "En la próxima petición puedes decir reintenta."
                                speech.enqueue("Se ha cortado la respuesta. " + message)
                                return continuing and not self.stop.is_set()
                            answer = "No he podido pedir una respuesta. Puedes decir reintenta."
                        if not self.stop.is_set():
                            speech.finish(answer)
                    return continuing and not self.stop.is_set()
                except (OSError, EOFError, ValueError, wave.Error, subprocess.SubprocessError):
                    if self.stop.is_set():
                        return False
                    LOG.warning("No se pudo reproducir el turno", exc_info=True)
                    repair = ("Di reintenta." if self.dialogue.retry_id
                              else "Repite la petición.")
                    target = capture.path.parent / "delivery-error.wav"
                    synthesize("Se ha cortado mi respuesta. " + repair, target)
                    play(target, volume=self.audio_settings.get("volume", .60))
                    return continuing and not self.stop.is_set()
            with self.dialogue.delivery():
                start = time.monotonic()
                try:
                    answer = self.dialogue.reply(phrase)
                    LOG.info("Diálogo %.2f s", time.monotonic() - start)
                except Exception as error:
                    LOG.warning("Diálogo fallido: %s", error)
                    answer = "No he podido pedir una respuesta. Puedes decir reintenta."
                if self.stop.is_set():
                    raise InterruptedError()
                try:
                    speak(answer, capture.path.parent, released_at, **self.audio_settings)
                    return continuing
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

    with Engines(settings.get("whisper_threads", 4)) as engines, resident(selection, stop) as render, ThreadPoolExecutor(max_workers=1) as pool:
        worker = TurnWorker(config.get("playback", {}), settings.get("whisper_threads", 4), stop)
        worker.audio_settings["render"] = render
        worker.sentences = settings.get("sentence_playback", False)
        worker.stream = settings.get("stream_text", False)
        progressive = settings.get("progressive_stt", False)
        adaptive = settings.get("adaptive_context", False)
        LOG.info("Clásico progresivo=%s contexto_variable=%s texto=%s frases=%s",
                 progressive, adaptive, worker.stream, worker.sentences)

        def capture(device):
            name = selected()
            if name not in FILES:
                return ResidentCapture(device, engines, name)
            if progressive or name != "base":
                return ProgressiveCapture(device, worker.whisper_threads, adaptive, FILES[name])
            return Capture(device)

        worker.capture_factory = capture
        controller = ButtonController(audio_device, lambda clip, at: pool.submit(worker, clip, at), capture)
        controller.notice = worker.audio_settings
        try:
            run_input("classic", controller, config.get("movement", {}).get("port"), stop)
        finally:
            worker.failed_audio.take()
