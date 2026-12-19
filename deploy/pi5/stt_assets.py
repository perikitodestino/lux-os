"""Install the vetted STT bundle from staging, never import the experiment."""
import hashlib
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from layout import ROOT, safe, require

HERE = Path(__file__).parent


def install():
    models = safe(ROOT, "models/whisper/stt-v1")
    runtime = safe(ROOT, "runtime/whisper/stt-v1")
    source = safe(ROOT, "tmp/deployment/stt-import")
    if not source.exists():
        source = safe(ROOT, "experiments/pi5/stt-20261219")
    with TemporaryDirectory(dir=safe(ROOT, "tmp/deployment")) as tmp:
        work = Path(tmp)
        stage = work / "weights"
        entries = (HERE / "stt.sha256").read_text().splitlines()
        require(len(entries) == 10, "Incomplete STT manifest")
        for entry in entries:
            digest, name = entry.split()
            target = safe(models if models.exists() else stage, Path(name).relative_to("models"))
            if not models.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(safe(source, name), target)
            with target.open("rb") as f:
                require(hashlib.file_digest(f, "sha256").hexdigest() == digest, name)
        libs = runtime if runtime.exists() else work / "libs"
        if not runtime.exists():
            subprocess.run(["python3", "-m", "venv", work / "build"], check=True)
            subprocess.run([work / "build/bin/python", "-m", "pip", "install", "-q",
                            "--no-cache-dir", "--no-compile", "--target", libs,
                            "-r", HERE / "stt.lock"], check=True)
        subprocess.run(["python3", "-BS", "-c",
                        "import sys; sys.path.insert(0,sys.argv[1]); import faster_whisper,sherpa_onnx",
                        libs], check=True)
        if not runtime.exists():
            libs.rename(runtime)
        if not models.exists():
            stage.rename(models)


if __name__ == "__main__":
    install()
