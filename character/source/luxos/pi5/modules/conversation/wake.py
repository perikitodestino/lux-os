"""Own ALSA only while classic voice is idle. No audio goes to the panel."""
from collections import deque
from contextlib import contextmanager
import logging
from pathlib import Path
from select import select
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread
import time

from modules.paths import CONVERSATION, PIPER
from modules.playback.audio import speak
from .preference import wake_mode

LOG = logging.getLogger("lux.wake")


def pipewire_playing():
    # PipeWire holds the ALSA sink RUNNING for several seconds after pw-play exits.
    now = time.monotonic()
    if now < getattr(pipewire_playing, "until", 0):
        return pipewire_playing.active
    try:
        links = subprocess.check_output(["pw-link", "-l"], timeout=.45, text=True)
    except (OSError, subprocess.SubprocessError):
        return True
    pipewire_playing.active = any("|->" in line and "alsa_output." in line for line in links.splitlines())
    pipewire_playing.until = now + .2
    return pipewire_playing.active


def playing():
    for path in Path("/proc/asound").glob("card*/pcm*p/sub*/status"):
        try:
            state = path.read_text()
            if "RUNNING" not in state:
                continue
            owner = next((line.split()[-1] for line in state.splitlines() if "owner_pid" in line), "")
            if owner.isdigit() and (Path("/proc") / owner / "comm").read_text().strip() == "pipewire":
                if not pipewire_playing():
                    continue
            return True
        except OSError:
            continue
    return False


def close(process):
    if process is not None:
        if process.poll() is None:
            process.kill()
        process.wait()
        process.stdout.close()


@contextmanager
def detector():
    proc = subprocess.Popen([str(PIPER), "-B", "-m", "modules.conversation.detector"],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    try:
        if not select([proc.stdout], [], [], 20)[0] or proc.stdout.readline() != b"ready\n":
            raise RuntimeError("Detector unavailable")
        yield proc
    finally:
        close(proc)
        proc.stdin.close()


class Wake(Thread):
    def __init__(self, voice, stop):
        super().__init__(name="lux-wake", daemon=True)
        self.voice, self.stop = voice, stop
        self.control = voice.controller
        self.mic = None
        self.phase = "off"
        self.count = 0
        self.stats = dict.fromkeys(("speech", "weak", "late", "similar", "other"), 0)
        self.silent = False

    def release(self):
        # Caller holds the same lock as the manual start path.
        mic, self.mic = self.mic, None
        if mic is not None:
            close(mic)

    def valid(self, mode):
        return (not self.stop.is_set() and wake_mode(CONVERSATION) == mode
                and self.control.state() == "idle")

    def run(self):
        while not self.stop.is_set():
            try:
                mode = wake_mode(CONVERSATION)
                self.silent = mode == "test"
                if mode == "off":
                    self.phase = "off"
                    self.stop.wait(.25)
                    continue
                self.phase = "loading"
                with detector() as engine:
                    while not self.stop.is_set() and wake_mode(CONVERSATION) == mode:
                        with self.voice.lock:
                            free = self.valid(mode)
                        if not free or playing():
                            self.phase = "paused"
                            self.stop.wait(.25)
                            continue
                        if self.listen(engine, mode, False) == "prompt" and mode == "on":
                            with self.voice.lock:
                                if not self.valid(mode) or playing():
                                    continue
                                self.phase = "prompt"
                            with TemporaryDirectory(prefix="wake-") as scratch:
                                speak("Dime", Path(scratch), **self.control.notice)
                            self.stop.wait(.12)
                            self.listen(engine, mode, True)
            except Exception:
                LOG.exception("Detector de voz no disponible")
                self.phase = "error"
                self.stop.wait(3)
            finally:
                with self.voice.lock:
                    self.release()

    def listen(self, engine, mode, follow):
        history = deque(maxlen=64)
        clip = None
        engine.stdin.write(b"F" if follow else b"W")
        engine.stdin.flush()
        with self.voice.lock:
            if not self.valid(mode):
                return
            self.phase = "listening" if follow else "waiting"
            self.mic = mic = subprocess.Popen(
                ["arecord", "-q", "-D", self.control.audio_device, "-c", "1", "-r", "16000",
                 "-f", "S16_LE", "-t", "raw", "--period-size=512", "--buffer-size=8192"],
                stdout=subprocess.PIPE, bufsize=0)
        try:
            while not self.stop.is_set():
                with self.voice.lock:
                    if mic is not self.mic or not self.valid(mode):
                        return
                if playing():
                    return
                if not select([mic.stdout], [], [], .25)[0]:
                    continue
                frame = mic.stdout.read(1024)
                if len(frame) != 1024:
                    raise RuntimeError("Audio interrumpido")
                history.append(frame)
                engine.stdin.write(b"A" + frame)
                engine.stdin.flush()
                if not select([engine.stdout], [], [], 3)[0]:
                    raise RuntimeError("Detector timeout")
                event = engine.stdout.readline().split()
                if not event:
                    raise RuntimeError("Detector stopped")
                code = event[0].decode()
                if mode == "test" and code in self.stats:
                    self.stats[code] += 1
                if event[0] == b"detected":
                    self.count += 1
                    self.phase = "listening"
                    if mode == "test":
                        self.phase = "matched"
                        self.stop.wait(.65)
                        return
                    clip = self.control.capture_factory(None)
                    clip.invoked = True
                    clip.samples.write_bytes(b"".join(list(history)[-int(event[1]):]))
                elif follow and clip is None:
                    clip = self.control.capture_factory(None)
                    clip.samples.write_bytes(frame)
                elif clip:
                    with clip.samples.open("ab") as out:
                        out.write(frame)
                if event[0] in (b"timeout", b"prompt"):
                    return event[0].decode()
                if event[0] == b"turn":
                    with self.voice.lock:
                        if self.mic is mic and self.valid(mode) and not playing():
                            self.release()
                            self.control.error = None
                            self.control.turn = self.control.submit(clip, time.monotonic())
                            clip = None
                    return
        except (ValueError, OSError):
            if self.mic is mic:
                raise
        finally:
            with self.voice.lock:
                if self.mic is mic:
                    self.release()
            if clip:
                clip.cleanup()
