"""Run from isolated Linux staging with PYTHONPATH=luxos/pi5. No microphone or API."""
import logging
from pathlib import Path
import subprocess
import tempfile
import time
import wave
from unittest.mock import patch

from modules.conversation.progressive import ProgressiveCapture, RATE
from modules.listening.audio import transcribe
from modules.playback.audio import synthesize

logging.basicConfig(level=logging.INFO)
now = time.monotonic
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    source = root / "source.wav"
    phrase = "Esta mañana he salido de casa para comprar unas ruedas nuevas. Después he vuelto a casa para preparar la comida."
    synthesize(phrase, source)
    pcm = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", str(source),
                                   "-ac", "1", "-ar", "16000", "-f", "s16le", "-"])
    data = pcm * 2 + bytes(RATE) + pcm
    samples = root / "micro.pcm"
    samples.touch()
    with patch("modules.listening.audio.Capture.__init__", return_value=None):
        ProgressiveCapture.samples = samples
        ProgressiveCapture.path = root / "micro.wav"
        capture = ProgressiveCapture("mock", 4)
    start = now()
    with samples.open("wb", buffering=0) as stream:
        for i in range(0, len(data), RATE//10):
            stream.write(data[i:i+RATE//10])
            time.sleep(max(0, start + min(i+RATE//10, len(data))/RATE - now()))
    capture.done.set()
    released = now()
    capture.worker.join()
    print("seconds", (released-start), "processed", capture.offset/RATE, flush=True)
    progressive = capture.transcript()
    print("residual", now()-released, progressive, flush=True)
    with wave.open(str(capture.path), "wb") as w:
        w.setparams((1,2,16000,0,"NONE","not compressed"))
        w.writeframes(data)
    start = now()
    baseline = transcribe(capture.path)
    print("baseline", now()-start, baseline, flush=True)
