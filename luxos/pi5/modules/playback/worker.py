"""One local, Spanish speech engine per child. Keep heavy imports out of Lux."""
from pathlib import Path
import json
import re
import sys
import tempfile
import wave


def engine(folder, key):
    kind, voice = key.split("/", 1)
    root = folder / kind
    if kind == "phonon":
        import ptts
        model = ptts.TTS(model=str(root), lang="es", quant="q8")
        import numpy as np

        def render(text):
            samples = model.synth(text)
            boosted = np.asarray(samples) * 10 ** (9 / 20)
            # Compress only the peaks above the knee to preserve quiet speech.
            knee, ceiling = .72, .98
            magnitude = np.abs(boosted)
            excess = np.maximum(magnitude - knee, 0)
            compressed = knee + (ceiling - knee) * np.tanh(excess / (ceiling - knee))
            return np.copysign(np.where(magnitude > knee, compressed, magnitude), boosted)

        return model.sample_rate, render
    if kind == "kokoro":
        from kokoro_onnx import Kokoro
        model = Kokoro(str(root / "kokoro-v1.0.int8.onnx"), str(root / "voices-v1.0.bin"))
        return 24000, lambda text: model.create(text, voice=voice, lang="es")[0]
    if kind in {"mini", "pico"}:
        from kittenml.kittentts2_tiny.model import KittenTTS2Tiny
        model = KittenTTS2Tiny(str(root), backend="onnx")
        return 24000, lambda text: model.generate(text, voice=voice, language="es")
    if kind == "pocket":
        import torch
        import pocket_tts
        from pocket_tts import TTSModel
        torch.set_num_threads(4)
        torch.set_num_interop_threads(1)
        spec = Path(pocket_tts.__file__).parent / "config/spanish.yaml"
        source = spec.read_text()
        # The supplied checkpoint and tokenizer are local. No Hub fallback.
        source = re.sub(r"(?m)^weights_path_without_voice_cloning:.*$", "", source)
        source = re.sub(r"hf://\S+/model.safetensors@\w+", str(root / "model.safetensors"), source)
        source = re.sub(r"hf://\S+/tokenizer.json@\w+", str(root / "tokenizer.json"), source)
        if "hf://" in source:
            raise RuntimeError("Unexpected Pocket asset")
        with tempfile.TemporaryDirectory() as work:
            config = Path(work) / "spanish.yaml"
            config.write_text(source)
            model = TTSModel.load_model(config=str(config))
        ref = model.get_state_for_audio_prompt(str(root / "lola.safetensors"))
        return model.sample_rate, lambda text: model.generate_audio(ref, text).detach().cpu().numpy()
    raise ValueError("Motor desconocido")



def synthesize(synth, text, target):
    import numpy as np
    import textwrap
    rate, render = synth
    with wave.open(str(target), "wb") as out:
        out.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        for part in textwrap.wrap(text, width=175, break_on_hyphens=False):
            samples = np.asarray(render(part), dtype=np.float32).reshape(-1)
            if not len(samples) or not np.isfinite(samples).all() or np.max(np.abs(samples)) < .0001:
                raise ValueError("Invalid synthesized signal")
            out.writeframes(np.rint(samples.clip(-1, 1)*32767).astype("<i2").tobytes())


if __name__ == "__main__":
    import os
    # Reserve the original stdout for control messages even with native libraries.
    channel = os.fdopen(os.dup(1), "w", buffering=1)
    os.dup2(2, 1)
    active = engine(Path(sys.argv[1]), sys.argv[2])
    print("ready", file=channel)
    for line in sys.stdin:
        phrase, target = json.loads(line)
        synthesize(active, phrase, target)
        print("done", file=channel)
