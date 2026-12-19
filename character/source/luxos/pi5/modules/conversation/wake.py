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
from .preference import wake_mode, follow_seconds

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


def read_frame(source, stop):
    frame = bytearray()
    deadline = time.monotonic() + 2
    while len(frame) < 1024 and not stop.is_set() and time.monotonic() < deadline:
        if not select([source], [], [], .1)[0]:
            continue
        part = source.read(1024 - len(frame))
        if not part:
            break
        frame.extend(part)
    return bytes(frame)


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
                        seconds = follow_seconds(CONVERSATION) if mode == "on" else 0
                        result = self.listen(engine, mode, False, seconds)
                        if result == "prompt" and mode == "on":
                            with self.voice.lock:
                                if not self.valid(mode) or playing():
                                    continue
                                self.phase = "prompt"
                            with TemporaryDirectory(prefix="wake-") as scratch:
                                speak("Dime", Path(scratch), notice=True, **self.control.notice)
                            self.stop.wait(.12)
                            result = self.listen(engine, mode, True, seconds)
                        while self.resume(result, mode, seconds):
                            seconds = follow_seconds(CONVERSATION)
                            if not seconds:
                                break
                            result = self.listen(engine, mode, True, seconds)
            except Exception:
                LOG.exception("Detector de voz no disponible")
                self.phase = "error"
                self.stop.wait(3)
            finally:
                with self.voice.lock:
                    self.release()

    def resume(self, turn, mode, seconds):
        if turn is None or isinstance(turn, str):
            return False
        while not self.stop.wait(.04):
            if wake_mode(CONVERSATION) != mode or not follow_seconds(CONVERSATION):
                return False
            if not turn.done():
                self.phase = "paused"
                continue
            if turn.cancelled() or turn.exception() or turn.result() is not True:
                return False
            # Let the output stream drain before rearming the microphone.
            if self.stop.wait(.12):
                return False
            with self.voice.lock:
                self.control.completed()
                return self.valid(mode) and not playing()
        return False

    def listen(self, engine, mode, follow, seconds):
        history = deque(maxlen=64)
        clip = None
        engine.stdin.write(b"F" + bytes([seconds or 6]) if follow else b"W")
        engine.stdin.flush()
        with self.voice.lock:
            if not self.valid(mode):
                return
            self.phase = ("continuing" if seconds else "listening") if follow else "waiting"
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
                    if clip:
                        self.control.error = "Otra reproducción interrumpió la grabación. Repite la petición."
                    return
                if not select([mic.stdout], [], [], .25)[0]:
                    continue
                frame = read_frame(mic.stdout, self.stop)
                if self.mic is not mic or self.stop.is_set():
                    return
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
                if code == "noise" and clip:
                    clip.cleanup()
                    clip = None
                    history.clear()
                    self.phase = "continuing"
                    continue
                if event[0] == b"detected":
                    with self.voice.lock:
                        if self.mic is not mic:
                            return
                        self.count += 1
                        self.phase = "listening"
                    if mode == "test":
                        self.phase = "matched"
                        self.stop.wait(.65)
                        return
                    clip = self.control.capture_factory(None)
                    clip.invoked = True
                    clip.samples.write_bytes(b"".join(list(history)[-int(event[1]):]))
                elif follow and code == "speech" and clip is None:
                    with self.voice.lock:
                        if self.mic is not mic:
                            return
                        self.phase = "listening"
                    clip = self.control.capture_factory(None)
                    clip.samples.write_bytes(b"".join(list(history)[-8:]))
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
                            clip.continuous = bool(seconds)
                            self.control.turn = self.control.submit(clip, time.monotonic())
                            clip = None
                            return self.control.turn
                    return
        except (ValueError, OSError):
            if self.mic is mic:
                raise
        finally:
            with self.voice.lock:
                if self.mic is mic:
                    self.release()
                if self.phase == "listening":
                    self.phase = "paused"
            if clip:
                clip.cleanup()
