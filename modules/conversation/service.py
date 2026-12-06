from concurrent.futures import ThreadPoolExecutor
import logging
from pathlib import Path
import re
import subprocess
import time
import wave

import serial

from modules.listening.audio import Capture, has_voice, transcribe
from modules.playback.audio import speak

from .dialogue import Dialogue


LOG = logging.getLogger("lux.conversacion")
LINE = re.compile(rb"LUX1 (\d{1,12}) ([01])")


class TurnWorker:
    def __init__(self, audio_settings, whisper_threads, stop):
        self.dialogue = None
        self.audio_settings = audio_settings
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
            self.capture = self.capture_factory(self.audio_device)
            self.active_sequence = sequence
            LOG.info("Grabación iniciada (%s)", sequence)
        elif pressed and not previous[1]:
            LOG.info("Pulsación descartada durante el turno (%s)", sequence)
        return False


def run(settings, config, stop):
    port = settings["pico_port"]
    audio_device = settings.get("audio_device", "plughw:CARD=Device,DEV=0")
    with ThreadPoolExecutor(max_workers=1) as pool:
        worker = TurnWorker(config.get("playback", {}), settings.get("whisper_threads", 4), stop)
        controller = ButtonController(audio_device, lambda clip, at: pool.submit(worker, clip, at))
        try:
            while not stop.is_set():
                try:
                    with serial.Serial(port, 115200, timeout=0.06, write_timeout=0.5, exclusive=True) as usb:
                        LOG.info("Pico conectada: %s", port)
                        last_packet = time.monotonic()
                        pending = bytearray()
                        while not stop.is_set():
                            chunk = usb.read(usb.in_waiting or 1)
                            pending.extend(chunk)
                            while b"\n" in pending:
                                line, _, tail = pending.partition(b"\n")
                                pending = bytearray(tail)
                                match = LINE.fullmatch(line.strip())
                                if match:
                                    last_packet = time.monotonic()
                                    sequence = int(match[1])
                                    if controller.event(sequence, match[2] == b"1"):
                                        usb.write(f"LED {sequence}\n".encode())
                            if len(pending) > 1024:
                                pending.clear()
                            if time.monotonic() - last_packet > 2:
                                raise serial.SerialException("Sin estado reciente de la Pico")
                            controller.completed()
                except (OSError, RuntimeError) as error:
                    LOG.warning("Conexión o captura: %s", error)
                    try:
                        controller.disconnect()
                    except RuntimeError as cleanup:
                        LOG.warning("Al cerrar la captura: %s", cleanup)
                    stop.wait(0.7)
                controller.completed()
        finally:
            controller.disconnect()
