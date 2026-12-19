"""Inspect the policy and installation, without modifying or deleting findings."""
import sys
sys.dont_write_bytecode = True

import argparse
from pathlib import Path
import subprocess

from layout import ALLOWED, ID, LEGACY, POLICY, ROOT, SYSTEM, UNITS, check_release, current, release, safe


def source_issues(base):
    # Validate that a policy change travels with an architecture decision.
    policy = "deploy/pi5/layout.toml"
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=base).decode().splitlines()
    if git("status", "--porcelain", "--", policy):
        touched = git("diff", "--name-only", "HEAD", "--", "docs/architecture")
    else:
        rev = git("log", "-1", "--format=%H", "--", policy)
        touched = git("diff-tree", "-m", "--root", "--no-commit-id", "--name-only", "-r", *rev) if rev else []
    if not any(path.startswith("docs/architecture/") and path.endswith(".md") for path in touched):
        yield "Policy change requires architecture documentation in the same commit"
    files = subprocess.check_output(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard",
        "--", "luxos/pi5", "luxos/web", "deploy", "tools/voice-messenger", "experiments/desktop/voice/lux-dice"],
        cwd=base).decode().split("\0")
    for name in sorted(set(files) - {""}):
        file = base / name
        if file.suffix not in {".ts", ".tsx", ".astro", ".mjs", ".js", ".py", ".sh", ".service", ""}:
            continue
        if name in {"deploy/pi5/layout.py", "deploy/pi5/audit.py", "deploy/pi5/migrate_legacy.py"}:
            continue
        if not file.is_file() or file.resolve() != file:
            yield f"Unexpected path {name}"
            continue
        for line, text in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
            if LEGACY.search(text):
                yield f"{name}:{line}: forbidden legacy or absolute path"
    for name in ["pi5-layout", "configuration", "storage-policy"]:
        if not (base / f"docs/architecture/{name}.md").is_file():
            yield f"Missing architecture document: {name}"
    if not (base / "docs/installation/deployment.md").is_file():
        yield "Missing deployment procedure"


def links():
    refs = {SYSTEM / (name + ".service"): f"services/{name}.service" for name in UNITS}
    refs[ROOT / "README.md"] = "tools/maintenance/README.md"
    refs.update({ROOT / "tools" / name: "tools/" + name for name in ("maintenance", "audio", "pico")})
    refs[Path.home() / ".local/bin/lux-dice"] = "tools/audio/lux-dice"
    refs[Path.home() / ".local/bin/lux-pico.py"] = "tools/pico/link.py"
    return {link: ROOT / "luxos/current" / sub for link, sub in refs.items()}


def outside():
    home = Path.home()
    for pattern in (".local/share/lux-*", ".config/lux-*", ".cache/lux-*", ".local/state/lux*",
                    ".local/bin/lux-*", "lux-*", ".config/systemd/user/lux-*"):
        for path in home.glob(pattern):
            if path in links():
                continue
            # The owner reserved this specific old MP3 for manual removal.
            if path == home / ".local/share/lux-media" and path.is_dir() and not path.is_symlink():
                for item in path.iterdir():
                    if item.name not in {"player.mp3", "player.mp3.json"} or item.is_symlink():
                        yield item
                continue
            yield path


def installed():
    for path in outside():
        yield f"Outside layout: {path}"
    for path in ROOT.iterdir():
        if path.name not in ALLOWED | {"README.md"} or (path.is_symlink() and path.name != "README.md"):
            yield f"Unexpected root entry: {path}"
    for folder in POLICY["directories"]:
        if not safe(ROOT, folder).is_dir():
            yield f"Missing {folder}"
    for folder, allowed in {
        "luxos": {"current", "releases"}, "tools": {"maintenance", "audio", "pico"},
        "config": {"config.toml", "conversation", "movement", "secrets", "sensors"},
        "character": {"memory", "profile"}, "tmp": {"deployment", "player", "speech"},
        "runtime": {"python", "piper", "vision", "whisper", "tts-v1", "system-packages.tsv"},
        "models": {"piper", "vision", "whisper", "tts-v1", "wake-v1"},
        "backups": {"config", "pico", "character", "migration"},
    }.items():
        for item in safe(ROOT, folder).iterdir():
            if item.name not in allowed:
                yield f"Unknown {item}"
    for link, reference in links().items():
        if not link.is_symlink() or link.readlink() != reference or not link.exists():
            yield f"Incorrect link {link}"
    for folder, allowed in {
        "config/conversation": {"enabled", "mode", "voice", "notice", "model", "wake", "follow", "pause_ms", "stt", "control.lock"},
        "config/secrets": {"openai.key", "govee.json", "pico-link.json"},
        "config/sensors": {"claps.json"},
        "character/profile": {"profile.txt"},
    }.items():
        for item in safe(ROOT, folder).iterdir():
            if item.is_symlink() or not item.is_file() or item.name not in allowed:
                yield f"Unexpected configuration or profile entry: {item}"
    for child in (ROOT / "luxos/releases").iterdir():
        if not ID.fullmatch(child.name) or child.is_symlink():
            yield f"Unexpected release: {child}"
    active = current()
    if active:
        check_release(release(active))
    else:
        yield "No active release"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", action="store_true")
    args = parser.parse_args()
    issues = list(source_issues(Path(__file__).resolve().parents[2]) if args.source else installed())
    for issue in issues:
        print(issue)
    print(f"{len(issues)} issues")
    raise SystemExit(bool(issues))
