"""Validate selective-reading headers, local Markdown paths and index coverage."""
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
errors = []
files = subprocess.check_output(
    ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
    cwd=ROOT,
).decode("utf-8").split("\0")
paths = {path for path in files if path and (ROOT / path).is_file()}


def check_link(name, href):
    href = unquote(href.split("#", 1)[0])
    if not href or re.match(r"[a-z]+:", href, re.I):
        return
    target = (ROOT / name).parent / href
    try:
        relative = target.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        errors.append(f"{name}: outside repo {href}")
        return
    if relative not in paths and not any(p.startswith(relative + "/") for p in paths):
        errors.append(f"{name}: missing {href}")


documents = sorted(p for p in paths if p.endswith(".md"))
for name in documents:
    body = (ROOT / name).read_text(encoding="utf-8-sig")
    if name.startswith("docs/") or name.endswith("README.md"):
        header = "\n".join(body.splitlines()[:5])
        if not header.startswith("# ") or "Alcance" not in header or "Estado" not in header:
            errors.append(f"{name}: missing topic or status in first five lines")
    if name.startswith("docs/"):
        index = "docs/README.md"
        for folder in ("docs/experiments", "docs/project/decisions"):
            if name.startswith(folder + "/") and not name.endswith("/README.md"):
                index = folder + "/README.md"
        if index != name:
            entry = Path(name).relative_to(Path(index).parent).as_posix()
            if f"]({entry})" not in (ROOT / index).read_text(encoding="utf-8"):
                errors.append(f"{name}: not listed in {index}")
    for href in re.findall(r"\]\(([^)]+)\)", body):
        check_link(name, href)

print(f"{len(documents)} Markdown files checked, {len(errors)} issues")
for error in errors:
    print(error)
sys.exit(bool(errors))
