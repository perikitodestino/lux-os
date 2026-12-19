"""Streaming PCM detector. Runs under the pinned ONNX environment, without network."""
from array import array
from collections import deque
import ctypes as c
import json
import sys

from modules.paths import HOME, CONVERSATION
from .preference import pause_ms

WAKE_MODELS = HOME / "models/wake-v1"


def normalize(pcm):
    """Scale only the candidate sent to Vosk, never ALSA or Whisper."""
    samples = array("h", pcm)
    gain = min(10, 26000 / max(1, max(map(abs, samples), default=0)))
    return array("h", (int(sample * gain) for sample in samples)).tobytes()


class Recognizer:
    def __init__(self):
        lib = c.CDLL(str(WAKE_MODELS / "libvosk.so"))
        ptr, string, integer = c.c_void_p, c.c_char_p, c.c_int
        for name, result, args in (
            ("set_log_level", None, [integer]),
            ("model_new", ptr, [string]),
            ("model_find_word", integer, [ptr, string]),
            ("recognizer_new_grm", ptr, [ptr, c.c_float, string]),
            ("recognizer_accept_waveform", integer, [ptr, string, integer]),
            ("recognizer_final_result", string, [ptr]),
            ("recognizer_free", None, [ptr]),
            ("recognizer_set_words", None, [ptr, integer]),
        ):
            fn = getattr(lib, "vosk_" + name)
            fn.restype, fn.argtypes = result, args
            setattr(self, name, fn)
        self.lib = lib
        self.set_log_level(-1)
        self.model = self.model_new(bytes(WAKE_MODELS / "vosk-model-small-es-0.42"))
        if not self.model or self.model_find_word(self.model, b"lux") < 0:
            raise RuntimeError("Missing Lux vocabulary")
        grammar = ["lux", "luz", "lucas", "[unk]"]
        self.grammar = json.dumps(grammar, ensure_ascii=False).encode()

    def decode(self, pcm):
        pcm = normalize(pcm)
        # Vosk Reset keeps cumulative word timestamps. Start a fresh time base.
        self.handle = self.recognizer_new_grm(self.model, 16000, self.grammar)
        if not self.handle:
            raise RuntimeError("Vosk grammar unavailable")
        self.recognizer_set_words(self.handle, 1)
        try:
            if self.recognizer_accept_waveform(self.handle, pcm, len(pcm)) < 0:
                raise RuntimeError("Vosk decoder error")
            return json.loads(self.recognizer_final_result(self.handle)).get("result", [])
        finally:
            self.recognizer_free(self.handle)


class Vad:
    def __init__(self):
        import numpy as np
        import onnxruntime as ort
        self.np = np
        opts = ort.SessionOptions()
        opts.inter_op_num_threads = opts.intra_op_num_threads = 1
        self.session = ort.InferenceSession(str(WAKE_MODELS / "silero.onnx"), opts,
                                             providers=["CPUExecutionProvider"])
        self.rate = np.array(16000, dtype=np.int64)
        self.reset()

    def reset(self):
        self.state = self.np.zeros((2, 1, 128), dtype="float32")
        self.context = self.np.zeros((1, 64), dtype="float32")

    def __call__(self, frame):
        samples = self.np.frombuffer(frame, "<i2").astype("float32") / 32768
        data = self.np.concatenate((self.context, samples[None, :]), axis=1)
        out, self.state = self.session.run(None, {"input": data, "state": self.state, "sr": self.rate})
        self.context = data[:, -64:]
        return float(out[0, 0])


class Segment:
    """One local decision per speech onset. Frames are 32 ms, 16 kHz mono."""
    def __init__(self, decode, follow=False, seconds=6, pause=None):
        self.pause = pause
        self.timeout = (seconds * 1000 + 31) // 32
        self.decode = decode
        self.follow = follow
        self.reset()

    def reset(self):
        self.history = deque(maxlen=8)
        self.frames = []
        self.size = 0
        self.age = self.gap = self.wait = 0
        self.accepted = self.follow
        self.ignored = False
        self.end = 0

    def feed(self, frame, probability):
        speech = probability >= .5
        if self.ignored:
            self.gap = 0 if speech else self.gap + 1
            if self.gap >= 25:
                self.reset()
            return None
        if not self.size:
            self.history.append(frame)
            self.wait += 1
            if not speech:
                return "timeout" if self.follow and self.wait >= self.timeout else None
            # Freeze the threshold at speech onset, even if the panel changes mid-sentence.
            milliseconds = self.pause() if self.pause else 1000
            self.end_frames = (milliseconds + 31) // 32
            self.frames = list(self.history)
            self.size = len(self.frames)
        else:
            self.size += 1
            if not self.accepted:
                self.frames.append(frame)
        self.age += 1
        self.gap = 0 if speech else self.gap + 1
        if self.age == 1:
            return "speech"
        if not self.accepted and (self.age >= 32 or self.gap >= 13):
            words = self.decode(b"".join(self.frames))
            first = words[0] if words else {}
            if first.get("word") != "lux" or first["conf"] < .72 or first["start"] > .45:
                self.ignored = True
                self.frames.clear()
                if first.get("word") == "lux":
                    return "late" if first["start"] > .45 else "weak"
                return "similar" if first.get("word") == "luz" else "other"
            self.accepted = True
            self.end = first["end"]
            return "detected"
        if self.accepted:
            if self.gap >= 21 and not self.follow and (self.size-self.gap)*.032 <= self.end + .16:
                return "prompt"
            if self.follow and self.age <= self.gap + 1 and self.gap >= 6:
                waited = self.wait + self.age - 1
                self.reset()
                self.wait = waited
                return "noise"
            if self.gap >= self.end_frames:
                return "turn"


def main():
    rec, vad = Recognizer(), Vad()
    print("ready", flush=True)
    stream = sys.stdin.buffer
    while command := stream.read(1):
        if command in (b"W", b"F"):
            vad.reset()
            segment = Segment(rec.decode, command == b"F", stream.read(1)[0] if command == b"F" else 6,
                              pause=lambda: pause_ms(CONVERSATION))
            continue
        if command != b"A":
            raise ValueError("Invalid frame")
        frame = stream.read(1024)
        if len(frame) != 1024:
            return
        event = segment.feed(frame, vad(frame))
        if event == "detected":
            print("detected", len(segment.frames), flush=True)
        else:
            print(event or "-", flush=True)


if __name__ == "__main__":
    main()
