"""Provision pinned local voice detection resources without editing a release."""
from hashlib import sha256
from io import BytesIO
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZipFile
from layout import ROOT, safe, require

MODEL = "vosk-model-small-es-0.42"


def download(url, digest):
    with urlopen(url, timeout=90) as stream:
        data = stream.read()
    require(sha256(data).hexdigest() == digest, "Wake resource mismatch")
    return data


def provision():
    dest = safe(ROOT, "models/wake-v1")
    with TemporaryDirectory(dir=safe(ROOT, "tmp/deployment")) as tmp:
        from pathlib import Path
        target = Path(tmp) / "wake-v1"
        target.mkdir()
        (target / "silero.onnx").write_bytes(download(
            "https://raw.githubusercontent.com/snakers4/silero-vad/v6.2.1/src/silero_vad/data/silero_vad.onnx",
            "1a153a22f4509e292a94e67d6f9b85e8deb25b4988682b7e174c65279d8788e3"))
        with ZipFile(BytesIO(download(
                "https://files.pythonhosted.org/packages/a4/23/3130a69fa0bf4f5566a52e415c18cd854bf561547bb6505666a6eb1bb625/vosk-0.3.45-py3-none-manylinux2014_aarch64.whl",
                "54efb47dd890e544e9e20f0316413acec7f8680d04ec095c6140ab4e70262704"))) as wheel:
            (target / "libvosk.so").write_bytes(wheel.read("vosk/libvosk.so"))
        with ZipFile(BytesIO(download(
                f"https://alphacephei.com/vosk/models/{MODEL}.zip",
                "09b239888f633ef2f0b4e09736e3d9936acfd810bc65d53fad45261762c6511f"))) as archive:
            archive.extractall(target)
        if not dest.exists():
            target.rename(dest)
        else:
            for file in target.rglob("*"):
                if file.is_file():
                    require(file.read_bytes() == safe(dest, file.relative_to(target)).read_bytes(), "Unexpected resource")
        for file in sorted(dest.rglob("*")):
            if file.is_file():
                print(sha256(file.read_bytes()).hexdigest(), file.relative_to(ROOT))


if __name__ == "__main__":
    provision()
