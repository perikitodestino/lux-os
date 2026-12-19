"""Bounded single-reader STT. Prefer quiet pauses, otherwise cut at minimum energy."""
from array import array
import logging
import re
import subprocess
import threading
import time
import wave

from modules.paths import WHISPER, WHISPER_MODEL
from modules.listening.audio import Capture, has_voice, transcribe

LOG = logging.getLogger("lux.stt")
RATE = 32000  # bytes/s, mono s16le
FRAME = RATE // 50


def boundary(data, minimum=10):
    """Return a byte offset inside a quiet interval, keeping padding both sides."""
    quiet = 0
    candidate = 0
    for end in range(FRAME, len(data) + 1, FRAME):
        samples = array("h", data[end-FRAME:end])
        quiet = quiet + 1 if max(map(abs, samples)) < 240 else 0
        if quiet >= 30 and end >= minimum * RATE:
            if minimum == 4:
                return end - 15 * FRAME
            candidate = end - 15 * FRAME
            if end >= (minimum + 6) * RATE:
                break
    return candidate


def window(data, minimum=10):
    cut = boundary(data, minimum)
    if cut or len(data) < 25 * RATE:
        return cut
    # Prefer the lowest-energy frame in the last five seconds.
    return min(range(20 * RATE, 25 * RATE, FRAME),
               key=lambda i: sum(map(abs, array("h", data[i:i+FRAME]))))


def recognize(path, threads, seconds, cancel, adaptive=False, model=WHISPER_MODEL):
    command = [str(WHISPER), "-m",
               str(model), "-l", "es", "-t", str(threads),
               "-nt", "-np", "-otxt", "-of", str(path.with_suffix("")), "-f", str(path)]
    if adaptive and seconds < 27:
        command.extend(["-ac", str(max(400, int(seconds * 50) + 125))])
    with subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as proc:
        until = time.monotonic() + 240
        while proc.poll() is None:
            if cancel.wait(.04) or time.monotonic() > until:
                proc.kill()
                raise RuntimeError("Whisper interrumpido")
        if proc.returncode:
            raise RuntimeError("Whisper falló")
    return " ".join(path.with_suffix(".txt").read_text(encoding="utf-8").split())


class ProgressiveCapture(Capture):
    def __init__(self, device, threads, adaptive=False, model=WHISPER_MODEL):
        self.model = model
        self.minimum = 4 if model.parent.name == "hitz8" else 10
        super().__init__(device)
        self.threads = threads
        self.adaptive = adaptive
        self.done = threading.Event()
        self.cancel = threading.Event()
        self.offset = 0
        self.parts = []
        self.worker = threading.Thread(target=self.process_blocks, daemon=True)
        self.worker.start()

    def block(self, data, final=False):
        path = self.path.with_name("block.wav")
        with wave.open(str(path), "wb") as clip:
            clip.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
            clip.writeframes(data)
        if not has_voice(path):
            if final and self.parts and max(map(abs, array("h", data)), default=0) < 225:
                return
            raise ValueError("Segmento ambiguo")
        start = time.monotonic()
        text = recognize(path, self.threads, len(data)/RATE, self.cancel, self.adaptive, self.model)
        if not text or re.fullmatch(r"\[[^\]]*\]|\([^()]*\)", text):
            raise ValueError("Transcripción dudosa")
        self.parts.append(text)
        LOG.info("Whisper bloque %.2fs en %.2fs final=%s", len(data)/RATE, time.monotonic()-start, final)

    def process_blocks(self):
        try:
            scanned = 0
            while not self.done.wait(.35):
                if not self.samples.exists():
                    continue
                size = self.samples.stat().st_size
                if size - self.offset < 10 * RATE or size <= scanned:
                    continue
                with self.samples.open("rb") as source:
                    source.seek(self.offset)
                    data = source.read(25 * RATE)
                cut = window(data, self.minimum)
                scanned = size
                if cut:
                    self.block(data[:cut])
                    self.offset += cut
                    scanned = 0

        except Exception:
            LOG.warning("Bloque pendiente de revisión al cierre")

    def stop(self):
        released = time.monotonic()
        try:
            super().stop()
        finally:
            LOG.info("Cierre PCM %.3fs", time.monotonic()-released)
            self.done.set()
            self.worker.join()
            LOG.info("Whisper adelantado %.2fs, espera al cierre %.3fs", self.offset/RATE,
                     time.monotonic()-released)

    def cleanup(self):
        self.cancel.set()
        super().cleanup()

    def transcript(self):
        if not self.parts and not self.adaptive and self.samples.stat().st_size <= 25 * RATE:
            return transcribe(self.path, self.threads, self.model)
        with self.samples.open("rb") as source:
            while True:
                source.seek(self.offset)
                data = source.read(25 * RATE)
                if not data:
                    break
                cut = window(data, self.minimum) if len(data) == 25 * RATE or self.minimum == 4 else len(data)
                cut = cut or len(data)
                self.block(data[:cut], self.offset + cut == self.samples.stat().st_size)
                self.offset += cut
        return " ".join(self.parts)
