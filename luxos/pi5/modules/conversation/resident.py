"""Single TTS subprocess owned by classic conversation."""
from contextlib import contextmanager
import json
import os
import time
import logging
import subprocess
import sys
import threading
import tempfile

from modules.paths import PIPER, VOICES, TTS_LIBS, TTS_MODELS, RELEASE


LOG = logging.getLogger("lux.tts")


def serve(name):
    import wave
    from piper_tts import PiperVoice

    model = PiperVoice.load(VOICES / (name + ".onnx"))
    print("ready", flush=True)
    for line in sys.stdin:
        phrase, target = json.loads(line)
        with wave.open(target, "wb") as clip:
            model.synthesize_wav(phrase, clip)
        print("done", flush=True)


class Resident:
    def __init__(self, selection, interval=3 * 3600, stop=None):
        self.shutdown = stop or threading.Event()
        self.selection = selection
        self.interval = interval
        self.lock = threading.Lock()
        self.closed = threading.Event()
        self.work = None
        self.process = None

    def stop(self):
        if self.process is not None:
            self.process.kill()
            self.process.wait()
            self.process.stdin.close()
            self.process.stdout.close()
            self.process = None
        if self.work is not None:
            self.work.cleanup()
            self.work = None

    def expect(self, message, timeout):
        import select
        import time
        until = time.monotonic() + timeout
        while not select.select([self.process.stdout], [], [], .1)[0]:
            if self.shutdown.is_set() or time.monotonic() >= until:
                raise TimeoutError("TTS timeout")
        if self.process.stdout.readline().strip() != message:
            raise OSError("TTS worker failed")

    def start(self, voice):
        self.stop()
        cmd = [str(PIPER), "-u", "-m", "modules.conversation.resident", voice]
        env = os.environ.copy()
        if "/" in voice:
            from modules.playback.audio import catalog
            if voice not in catalog("voices"):
                raise OSError("Unknown TTS voice")
            cmd = ["python3", "-BSu", str(RELEASE / "pi5/modules/playback/worker.py"), str(TTS_MODELS), voice]
            # Native phonemizers and Torch leave files when the child is killed.
            self.work = tempfile.TemporaryDirectory(prefix="lux-tts-")
            env.update(TMPDIR=self.work.name, PYTHONPATH=os.pathsep.join(str(TTS_LIBS / part) for part in ("libs", "llama", "extra")),
                       HF_HUB_OFFLINE="1", OMP_NUM_THREADS="3", OPENBLAS_NUM_THREADS="1")
        self.process = subprocess.Popen(
            cmd, env=env, stderr=subprocess.DEVNULL,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8")
        self.expect("ready", 90)
        self.started = time.monotonic()
        self.voice = voice
        LOG.info("TTS residente listo (%s, pid %d)", voice, self.process.pid)

    def maintain(self):
        while not self.closed.is_set():
            with self.lock:
                try:
                    key = self.selection()
                    if (not self.process or self.process.poll() is not None or self.voice != key
                            or time.monotonic() - self.started >= self.interval):
                        self.start(key)
                except OSError:
                    self.stop()
                    LOG.warning("No se pudo precargar TTS")
            if self.closed.wait(2 if self.process else 30):
                return

    def render(self, phrase, output, *, voice):
        with self.lock:
            try:
                if not self.process or self.process.poll() is not None or self.voice != voice:
                    self.start(voice)
                self.process.stdin.write(json.dumps([phrase, str(output)]) + "\n")
                self.process.stdin.flush()
                self.expect("done", max(90, len(phrase) * 2) if "/" in voice else max(30, len(phrase) / 35))
                return
            except OSError:
                self.stop()
                if "/" in voice:
                    raise
                LOG.warning("Piper residente falló, usando síntesis individual")
        if self.shutdown.is_set():
            raise InterruptedError()
        from modules.playback.audio import synthesize
        synthesize(phrase, output, voice=voice)


@contextmanager
def resident(selection, stop=None):
    engine = Resident(selection, stop=stop)
    thread = threading.Thread(target=engine.maintain, daemon=True)
    thread.start()
    try:
        yield engine.render
    finally:
        engine.closed.set()
        thread.join()
        engine.stop()


if __name__ == "__main__":
    serve(sys.argv[1])
