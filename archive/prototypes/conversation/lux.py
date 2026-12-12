import argparse
from array import array
from concurrent.futures import ThreadPoolExecutor
import logging
import math
from pathlib import Path
import re
import signal
import subprocess
from tempfile import TemporaryDirectory
import time
import wave

import serial

from dialogo import Dialogue

LOG = logging.getLogger("lux")
SHARE = Path.home() / ".local/share"
STT = SHARE / "lux-stt"
TTS = SHARE / "lux-tts"
LINE = re.compile(rb"LUX1 (\d{1,12}) ([01])")


class Capture:
    def __init__(self, device):
        self.temp = TemporaryDirectory(prefix="lux-voz-")
        self.path = Path(self.temp.name) / "micro.wav"
        self.samples = self.path.with_suffix(".pcm")
        self.errors = Path(self.temp.name) / "arecord.log"
        try:
            with self.errors.open("wb") as error_file:
                self.process = subprocess.Popen(
                    ["arecord", "-q", "-D", device, "-c", "1", "-r", "16000", "-f",
                     "S16_LE", "-t", "raw", str(self.samples)],
                    stdout=subprocess.DEVNULL, stderr=error_file)
        except OSError:
            self.temp.cleanup()
            raise

    def ready(self):
        return self.samples.exists() and self.samples.stat().st_size >= 2

    def stop(self):
        stopping = self.process.poll() is None
        if stopping:
            self.process.send_signal(signal.SIGINT)
        try:
            self.process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()
        status = self.process.returncode
        if status not in {0, 130, -signal.SIGINT}:
            error = self.errors.read_text(errors="replace").strip()
            # ALSA can return EINTR while handling our SIGINT during a PCM read.
            if not (stopping and status == 1 and error.endswith("Interrupted system call")):
                raise RuntimeError(error or "Error de captura")
        if self.ready():
            with self.samples.open("rb") as samples, wave.open(str(self.path), "wb") as clip:
                clip.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
                while chunk := samples.read(65536):
                    clip.writeframesraw(chunk)

    def cleanup(self):
        try:
            self.stop()
        finally:
            self.temp.cleanup()


def has_voice(path):
    if not path.exists():
        return False
    try:
        with wave.open(str(path)) as clip:
            if clip.getnframes() < clip.getframerate() * 0.30:
                return False
            while chunk := clip.readframes(800):
                samples = array("h", chunk)
                rms = math.sqrt(sum(x * x for x in samples) / len(samples))
                if rms >= 115 and max(map(abs, samples)) >= 225:
                    return True
    except (EOFError, wave.Error):
        return False
    return False


def speak(phrase, scratch, released_at):
    output = scratch / "respuesta.wav"
    start = time.monotonic()
    subprocess.run(
        [str(TTS / "venv/bin/python"), "-m", "piper", "--data-dir", str(TTS / "voices"),
         "-m", "es_ES-sharvard-medium", "-f", str(output), "--", phrase],
        check=True, timeout=max(30, len(phrase) / 35), stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    with wave.open(str(output), "rb") as clip:
        duration = clip.getnframes() / clip.getframerate()
    LOG.info("Piper generó %.1f s de audio en %.2f s. Reproducción a %.2f s desde la suelta.",
             duration, time.monotonic() - start, time.monotonic() - released_at)
    subprocess.run(["pw-play", "--volume=0.60", str(output)], check=True, timeout=duration + 20)
    LOG.info("Reproducción terminada")


class TurnWorker:
    def __init__(self):
        self.dialogue = None

    def __call__(self, capture, released_at):
        try:
            capture.stop()
            if not has_voice(capture.path):
                LOG.info("Pulsación sin audio suficiente")
                return
            start = time.monotonic()
            subprocess.run(
                [str(STT / "whisper.cpp/build/bin/whisper-cli"), "-m", str(STT / "models/ggml-base.bin"),
                 "-l", "es", "-t", "4", "-nt", "-np", "-otxt", "-of",
                 str(capture.path.with_suffix("")), "-f", str(capture.path)],
                check=True, timeout=240, stdout=subprocess.DEVNULL,
            )
            phrase = re.sub(r"\s+", " ", capture.path.with_suffix(".txt").read_text(encoding="utf-8")).strip()
            LOG.info("Whisper %.2f s. Texto reconocido: %d caracteres", time.monotonic() - start, len(phrase))
            if not phrase or re.fullmatch(r"[\[(].*[\])]", phrase):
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
            try:
                speak(answer, capture.path.parent, released_at)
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


def serve(port, audio_device):
    stopping = False

    def stop(_signal, _frame):
        nonlocal stopping
        stopping = True

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    with ThreadPoolExecutor(max_workers=1) as pool:
        worker = TurnWorker()
        controller = ButtonController(audio_device, lambda clip, at: pool.submit(worker, clip, at))
        try:
            while not stopping:
                try:
                    with serial.Serial(port, 115200, timeout=0.06, write_timeout=0.5, exclusive=True) as usb:
                        LOG.info("Pico conectada: %s", port)
                        last_packet = time.monotonic()
                        pending = bytearray()
                        while not stopping:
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
                    time.sleep(0.7)
                controller.completed()
        finally:
            controller.disconnect()


def main():
    parser = argparse.ArgumentParser(description="Lux por pulsador USB")
    parser.add_argument("--port", required=True)
    parser.add_argument("--audio", default="plughw:CARD=Device,DEV=0")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    serve(args.port, args.audio)


if __name__ == "__main__":
    main()
