"""Single Piper subprocess owned by classic conversation."""
from contextlib import contextmanager
import json
import logging
from pathlib import Path
import subprocess
import sys
import threading

LOG = logging.getLogger("lux.piper")
ROOT = Path.home() / ".local/share/lux-tts"


def serve(name):
    import wave
    from piper_tts import PiperVoice

    model = PiperVoice.load(ROOT / "voices" / (name + ".onnx"))
    print("ready", flush=True)
    for line in sys.stdin:
        phrase, target = json.loads(line)
        with wave.open(target, "wb") as clip:
            model.synthesize_wav(phrase, clip)
        print("done", flush=True)


class Resident:
    def __init__(self, selection, interval=3 * 3600):
        self.selection = selection
        self.interval = interval
        self.lock = threading.Lock()
        self.closed = threading.Event()
        self.process = None

    def stop(self):
        if self.process is not None:
            self.process.kill()
            self.process.wait()
            self.process.stdin.close()
            self.process.stdout.close()
            self.process = None

    def expect(self, message, timeout):
        import select
        if not select.select([self.process.stdout], [], [], timeout)[0]:
            raise TimeoutError("Piper timeout")
        if self.process.stdout.readline().strip() != message:
            raise OSError("Piper worker failed")

    def start(self, voice):
        self.stop()
        self.process = subprocess.Popen(
            [str(ROOT / "venv/bin/python"), "-u", __file__, voice],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8")
        self.expect("ready", 20)
        self.voice = voice
        LOG.info("Piper residente listo (%s, pid %d)", voice, self.process.pid)

    def maintain(self):
        while not self.closed.is_set():
            with self.lock:
                try:
                    self.start(self.selection())
                except OSError:
                    self.stop()
                    LOG.warning("No se pudo precargar Piper")
            if self.closed.wait(self.interval):
                return

    def render(self, phrase, output, *, voice):
        with self.lock:
            try:
                if not self.process or self.process.poll() is not None or self.voice != voice:
                    self.start(voice)
                self.process.stdin.write(json.dumps([phrase, str(output)]) + "\n")
                self.process.stdin.flush()
                self.expect("done", max(30, len(phrase) / 35))
                return
            except OSError:
                self.stop()
                LOG.warning("Piper residente falló, usando síntesis individual")
        from modules.playback.audio import synthesize
        synthesize(phrase, output, voice=voice)


@contextmanager
def resident(selection):
    engine = Resident(selection)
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
