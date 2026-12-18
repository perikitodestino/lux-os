"""Reconstruct local wheel names only for ARM64 archives pinned by SHA-256."""
import hashlib
from pathlib import Path
import re
import shutil
import sys
import zipfile


def collect(dest):
    remaining = set()
    for lock in Path(__file__).parent.glob("*-requirements.txt"):
        remaining.update(re.findall(r"sha256:([a-f0-9]{64})", lock.read_text()))
    dest.mkdir()
    for path in (Path.home() / ".cache/pip/http-v2").rglob("*.body"):
        if not zipfile.is_zipfile(path):
            continue
        with path.open("rb") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
        if digest not in remaining:
            continue
        with zipfile.ZipFile(path) as wheel:
            info, = (n for n in wheel.namelist() if n.endswith(".dist-info/WHEEL"))
            tags = re.findall(r"^Tag: (\S+)", wheel.read(info).decode(), re.M)
            name = info.split(".dist-info/")[0] + "-" + next(t for t in tags if not t.startswith("py2-")) + ".whl"
            if Path(name).name != name:
                raise ValueError("Invalid wheel")
            shutil.copyfile(path, dest / name)
        remaining.remove(digest)
    if remaining:
        raise RuntimeError(f"Missing {len(remaining)} cached wheels")


if __name__ == "__main__":
    collect(Path(sys.argv[1]))
