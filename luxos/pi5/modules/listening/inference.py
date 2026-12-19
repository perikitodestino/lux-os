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


def run():
    source = sys.stdin.buffer
    while True:
        stream = model.create_stream() if online else None
        chunks = []
        while True:
            header = source.read(4)
            if not header:
                return
            size, = struct.unpack("<I", header)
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
        if online:
            stream.input_finished()
            drain(stream)
            text = model.get_result(stream)
        elif chunks:
            parts, _ = model.transcribe(np.concatenate(chunks), language="es",
                                        beam_size=5, without_timestamps=True, vad_filter=False)
            text = " ".join(s.text.strip() for s in parts)
        else:
            text = ""
        print(json.dumps(text.strip()), flush=True)


run()
