"""Common path and integrity checks for maintenance tools on Linux."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import tomllib

ROOT = Path.home() / "Lux"
POLICY = tomllib.loads(Path(__file__).with_name("layout.toml").read_text(encoding="utf-8"))
UNITS = POLICY["units"]
SYSTEM = Path.home() / ".config/systemd/user"
ID = re.compile(r"[0-9]{8}-[0-9]{6}-[a-f0-9]{12}")
ALLOWED = {Path(p).parts[0] for p in POLICY["directories"]}
LEGACY = re.compile(r"(?:\.local/(?:state/lux|share/lux-)|\.config/lux-|/home/[\w.-]+/|(?<![\w./])/(?:tmp|var/tmp)/|~/Lux/)")


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def safe(root, relative):
    """No traversal, symlink components, or redirection to a different tree."""
    rel = Path(relative)
    require(rel.parts and not rel.anchor and ".." not in rel.parts, f"Unsafe path: {relative}")
    require(root.is_absolute() and root.resolve() == root, f"Unsafe root: {root}")
    path = root
    for part in rel.parts:
        path /= part
        require(not path.is_symlink(), f"Symlink in destination: {path}")
    return path


def initialize():
    require(ROOT.resolve() == ROOT, "Unsafe Lux root")
    ROOT.mkdir(mode=0o700, exist_ok=True)
    require(ROOT.stat().st_mode & 0o077 == 0, "Lux root must be private")
    for directory in POLICY["directories"]:
        safe(ROOT, directory).mkdir(parents=True, exist_ok=True, mode=0o700)


def release(name):
    require(ID.fullmatch(name), "Invalid version identifier")
    return safe(ROOT, f"luxos/releases/{name}")


def current():
    link = safe(ROOT, "luxos") / "current"
    if not link.is_symlink():
        require(not link.exists(), "Current is not a symlink")
        return None
    target = os.readlink(link)
    name = Path(target).name
    require(target == f"releases/{name}" and release(name).is_dir(), "Unexpected current link")
    return name


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def inventory(folder, exclude=()):
    entries = {}
    for path in sorted(folder.rglob("*")):
        name = path.relative_to(folder).as_posix()
        if name in exclude:
            continue
        if path.is_symlink():
            link = os.readlink(path)
            require(name.startswith("web/node_modules/") and not Path(link).is_absolute()
                    and path.resolve(strict=True).is_relative_to(folder / "web/node_modules"),
                    f"Unexpected link: {name}")
            entries[name] = "link:" + link
        elif path.is_file():
            entries[name] = digest(path)
        else:
            require(path.is_dir(), f"Unexpected file type: {name}")
    return entries


def check_release(folder):
    path = safe(folder, "manifest.json")
    meta = json.loads(path.read_text())
    require(meta["id"] == folder.name and ID.fullmatch(folder.name), "Wrong release")
    require(re.fullmatch("[a-f0-9]{40}", meta["commit"]) and folder.name.endswith(meta["commit"][:12]),
            "Release/revision mismatch")
    require({p.name for p in folder.iterdir()} == set(POLICY["release"]) | {"manifest.json"},
            "Unexpected release contents")
    for filename in ("pi5/main.py", "web/dist/server/entry.mjs", "tools/maintenance/layout.toml",
                     *(f"services/{u}.service" for u in UNITS)):
        require(safe(folder, filename).is_file(), f"Missing {filename}")
    actual = inventory(folder, {"manifest.json"})
    mismatch = [p for p in actual.keys() | meta["files"].keys() if actual.get(p) != meta["files"].get(p)]
    require(not mismatch, f"Integrity mismatch: {mismatch[:5]}")
    return meta


@contextmanager
def lock():
    import fcntl
    os.umask(0o077)
    initialize()
    with safe(ROOT, "tmp/deployment/lock").open("a") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def switch(name):
    # Both names belong to the same directory and filesystem.
    version = release(name)
    require(version.is_dir(), "Release missing")
    current()
    folder = ROOT / "luxos"
    tmp = folder / f".next-{os.getpid()}"
    tmp.symlink_to(f"releases/{name}")
    try:
        tmp.replace(folder / "current")
    finally:
        tmp.unlink(missing_ok=True)
