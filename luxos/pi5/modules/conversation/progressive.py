"""Single-reader speculative STT. Only silence can delimit an accepted block."""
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


def boundary(data):
    """Return a byte offset inside a quiet interval, keeping padding both sides."""
    quiet = 0
    candidate = 0
    for end in range(FRAME, len(data) + 1, FRAME):
        samples = array("h", data[end-FRAME:end])
        quiet = quiet + 1 if max(map(abs, samples)) < 240 else 0
        if quiet >= 30 and end >= 10 * RATE:
            candidate = end - 15 * FRAME
            if end >= 16 * RATE:
                break
    return candidate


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
        super().__init__(device)
        self.threads = threads
        self.adaptive = adaptive
        self.done = threading.Event()
        self.cancel = threading.Event()
        self.offset = 0
        self.parts = []
        self.failed = False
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
        if not text or re.fullmatch(r"[\[(].*[\])]", text) or re.search(r"(.{10,})\1{2}", text):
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
                cut = boundary(data)
                scanned = size
                if cut:
                    self.block(data[:cut])
                    self.offset += cut
                    scanned = 0
                elif len(data) >= 25 * RATE:
                    # No safe boundary: leave the remainder for one final pass.
                    return
        except Exception:
            self.failed = True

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
        if not self.failed and (self.parts or self.adaptive):
            try:
                with self.samples.open("rb") as source:
                    source.seek(self.offset)
                    tail = source.read()
                LOG.info("Whisper cola final %.2fs", len(tail)/RATE)
                self.block(tail, True)
                text = " ".join(self.parts)
                if not re.match(
                    r"(?i)^(?:[¿¡]?lu[xz][, ]+)?(?:recuerda|olvida|corrige|cambia|he elegido|al final|modo|activa|desactiva|sal del|nueva|empieza|reintenta|int[eé]nta)", text
                ):
                    return text
            except (OSError, ValueError, RuntimeError):
                pass
        LOG.info("Whisper pasada completa")
        return transcribe(self.path, self.threads, self.model)
