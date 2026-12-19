"""Promote verified local CPU assets. No Hub access during installation or use."""
import hashlib
import importlib.metadata
import json
from pathlib import Path
from layout import ROOT, safe, require

HERE = Path(__file__).parent
VOICES = {
    "phonon/default": ["Phonon", "Español Q8"],
    **{"mini/"+v: ["Kitten Mini", v.title()] for v in ("lucia", "carmen", "javier", "diego")},
    **{"kokoro/"+v: ["Kokoro", v[3:].title()] for v in ("ef_dora", "em_alex", "em_santa")},
    "pocket/lola": ["Pocket TTS", "Lola"],
    "neu/mateo": ["NeuTTS Nano", "Mateo Q4"],
}
NOTICES = {"pico/"+v: ["Kitten Pico", v.title()] for v in ("sofia", "elena", "pablo", "mateo")}


def install():
    src = safe(ROOT, "tmp/deployment/tts-v1")
    models = safe(ROOT, "models/tts-v1")
    runtime = safe(ROOT, "runtime/tts-v1")
    weights = models if models.exists() else safe(src, "weights")
    stage = safe(src, "runtime")
    if not runtime.exists():
        stage.mkdir(exist_ok=True)
        for part in ("libs", "extra", "llama"):
            dest = safe(stage, part)
            if not dest.exists():
                safe(src, part).rename(dest)
    libs = runtime if runtime.exists() else stage
    actual = [f"{part} {item.name}=={item.version}" for part in ("libs", "extra", "llama")
              for item in importlib.metadata.distributions(path=[str(safe(libs, part))])]
    require(sorted(actual) == sorted((HERE / "tts.lock").read_text().splitlines()), "TTS dependencies")
    files = {}
    for entry in (HERE / "tts.sha256").read_text().splitlines():
        digest, name = entry.split()
        with safe(weights, name).open("rb") as f:
            require(hashlib.file_digest(f, "sha256").hexdigest() == digest, name)
        files.setdefault(name.split("/")[0], []).append(name)
    catalog = dict(voices=VOICES, notices=NOTICES, files=files)
    path = safe(weights, "catalog.json")
    if not models.exists():
        path.write_text(json.dumps(catalog))
    require(json.loads(path.read_text()) == catalog, "Wrong TTS catalog")
    if not runtime.exists():
        stage.rename(runtime)
    if not models.exists():
        weights.rename(models)


if __name__ == "__main__":
    install()
