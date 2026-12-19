from array import array
import logging
import math
from pathlib import Path
import re
import signal
import subprocess
from tempfile import TemporaryDirectory
import time
import wave

from modules.paths import WHISPER, WHISPER_MODEL


LOG = logging.getLogger("lux.escucha")


class Capture:
    def __init__(self, device):
        self.temp = TemporaryDirectory(prefix="lux-voz-")
        self.path = Path(self.temp.name) / "micro.wav"
        self.samples = self.path.with_suffix(".pcm")
        self.process = None
        if device is None:
            return  # The wake reader supplies PCM from its existing ALSA stream.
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
        if self.process is not None:
            self._stop_recorder()
        if self.ready():
            with self.samples.open("rb") as samples, wave.open(str(self.path), "wb") as clip:
                clip.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
                while chunk := samples.read(65536):
                    clip.writeframesraw(chunk)

    def _stop_recorder(self):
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


def transcribe(path, threads=4, model=WHISPER_MODEL):
    start = time.monotonic()
    subprocess.run(
        [str(WHISPER), "-m", str(model),
         "-l", "es", "-t", str(threads), "-nt", "-np", "-otxt", "-of",
         str(path.with_suffix("")), "-f", str(path)],
        check=True, timeout=240, stdout=subprocess.DEVNULL,
    )
    phrase = re.sub(r"\s+", " ", path.with_suffix(".txt").read_text(encoding="utf-8")).strip()
    LOG.info("Whisper %.2f s. Texto reconocido: %d caracteres", time.monotonic() - start, len(phrase))
    return phrase
