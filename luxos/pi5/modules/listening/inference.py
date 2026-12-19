"""One private CPU process per selected resident recognizer. Mono 16 kHz PCM."""
from pathlib import Path
import json
import sys
import struct

sys.path.insert(0, sys.argv[1])
import numpy as np

root = Path(sys.argv[2])
threads = int(sys.argv[3])
online = root.name == "surus"
if online:
    import sherpa_onnx
    model = sherpa_onnx.OnlineRecognizer.from_transducer(
        tokens=str(root / "tokens.txt"), num_threads=threads,
        **{k: str(root / (k + ".int8.onnx")) for k in ("encoder", "decoder", "joiner")})
else:
    from faster_whisper import WhisperModel
    model = WhisperModel(str(root), device="cpu", cpu_threads=threads,
                         compute_type="int8", local_files_only=True)


def drain(stream):
    while model.is_ready(stream):
        model.decode_stream(stream)


def decode(data):
    parts, _ = model.transcribe(data, language="es", beam_size=5,
                                temperature=0, without_timestamps=True, vad_filter=False)
    return " ".join(s.text.strip() for s in parts)


def run():
    source = sys.stdin.buffer
    print("ready", flush=True)
    while True:
        stream = model.create_stream() if online else None
        chunks = []
        words = []
        count = 0
        while True:
            header = source.read(4)
            if not header:
                return
            size, = struct.unpack("<I", header)
            if size == 0xffffffff:
                print(json.dumps(None), flush=True)
                break
            if not size:
                break
            pcm = source.read(size)
            if len(pcm) != size:
                return
            samples = np.frombuffer(pcm, dtype="<i2").astype("float32") / 32768
            if online:
                for offset in range(0, len(samples), 512):
                    stream.accept_waveform(16000, samples[offset:offset+512])
                    drain(stream)
            else:
                chunks.append(samples)
                count += len(samples)
                if count >= 16 * 16000:
                    data = np.concatenate(chunks)
                    energy = np.abs(data[10*16000:16*16000]).reshape(-1, 320).sum(axis=1)
                    quiet = np.flatnonzero(energy < .3)
                    cut = 10*16000 + 320*int(quiet[-1] if quiet.size else energy.argmin())
                    words.append(decode(data[:cut]))
                    chunks = [data[cut:].copy()]
                    count = len(chunks[0])
            sys.stdout.buffer.write(b"+")
            sys.stdout.buffer.flush()
        if size == 0xffffffff:
            continue
        if online:
            stream.input_finished()
            drain(stream)
            text = model.get_result(stream)
        elif chunks:
            words.append(decode(np.concatenate(chunks)))
            text = " ".join(words)
        else:
            text = ""
        print(json.dumps(text.strip()), flush=True)


run()
