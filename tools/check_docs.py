"""Check Lux topic headers, links, section anchors, indexes and the llms.txt map."""

from collections import Counter
import html
from pathlib import Path, PurePosixPath
import posixpath
import re
import subprocess
import sys
import unicodedata
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
MAP = "llms.txt"
MARKER = "<!-- Inventario de documentos y recursos de referencia -->"
REFERENCES = {
    ".md", ".mdx", ".txt", ".rst", ".adoc", ".pdf", ".docx", ".html",
    ".avif", ".webp", ".svg", ".png", ".jpg", ".jpeg", ".gif",
    ".json", ".toml", ".lock", ".sha256", ".yaml", ".yml", ".service",
    ".ini", ".cfg", ".csv", ".stl", ".dxf", ".step",
}
LINK = re.compile(r'\[[^\]\n]*\]\(\s*(?:<([^>\n]+)>|([^\s)]+))(?:\s+["\'][^"\']*["\'])?\s*\)')
ENTRY = re.compile(r"- \[([^\]]+)\]\(([^)]+)\) — (\S.*)")
ANCHOR = re.compile(r"""<(?:a|span)\b[^>]*?\b(?:id|name)=["']([^"']+)["']""", re.I)
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")


def is_reference(name):
    path = PurePosixPath(name)
    return (path.suffix.lower() in REFERENCES or name.endswith(".tar.gz")
            or path.name in {".gitignore", ".gitattributes", "LICENSE", "NOTICE"})


def visible_lines(text):
    """Only parse prose. Fences can contain fake headings, links or PowerShell."""
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{" + str(len(fence)) + r",}\s*", line):
                fence = None
        elif match := FENCE.match(line):
            fence = match[1]
        else:
            yield number, line


def slug(title):
    title = re.sub(r"\s+#+\s*$", "", title)
    title = LINK.sub(lambda m: m[0].split("](")[0][1:], title)
    title = html.unescape(re.sub(r"<[^>]*>", "", title)).lower().strip()
    return "".join("-" if c == " " else c for c in title
                   if c in " -_" or unicodedata.category(c)[0] in "LMN")


def anchors(lines):
    ids, headings = set(), set()
    for _, line in lines:
        if match := re.match(r"^ {0,3}#{1,6}\s+(.+)$", line):
            base = slug(match[1])
            key = base
            count = 0
            while key in headings:
                count += 1
                key = f"{base}-{count}"
            headings.add(key)
        ids.update(ANCHOR.findall(without_code(line)))
    return ids | headings


def without_code(line):
    return re.sub(r"(`+).*?\1", "", line)


def check_catalogue(lines, paths, errors):
    markers = [n for n, line in lines if line == MARKER]
    if len(markers) != 1:
        errors.append(f"{MAP}: expected one inventory marker")
        return 0
    listed = Counter()
    for n, line in lines:
        if n <= markers[0] or not line.startswith("- ["):
            continue
        row = ENTRY.fullmatch(line)
        if not row or not row[1].strip():
            errors.append(f"{MAP}:{n}: malformed catalogue entry")
            continue
        name = unquote(row[2])
        listed[name] += 1
        if name not in paths:
            errors.append(f"{MAP}:{n}: missing {name}")
        if listed[name] == 2:
            errors.append(f"{MAP}:{n}: duplicate catalogue entry {name}")
    for name in sorted(p for p in paths if is_reference(p) and p not in listed):
        errors.append(f"{MAP}: missing catalogue entry {name}")
    return len(listed)


def index_for(name):
    for folder in ("docs/experiments", "docs/project/decisions"):
        if name.startswith(folder + "/") and not name.endswith("/README.md"):
            return folder + "/README.md"
    return "docs/README.md"


def main():
    files = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT,
    ).decode("utf-8").split("\0")
    paths = {p for p in files if p and (ROOT / p).is_file()}
    documents = sorted(p for p in paths if p.lower().endswith((".md", ".mdx")))
    errors = []
    prose = {}
    for name in documents + [MAP]:
        if name not in paths:
            errors.append(f"missing {name}")
            continue
        body = (ROOT / name).read_text(encoding="utf-8-sig")
        if name.startswith("docs/") or name.endswith("README.md"):
            header = "\n".join(body.splitlines()[:5])
            if not header.startswith("# ") or "Alcance" not in header or "Estado" not in header:
                errors.append(f"{name}: missing topic or status in first five lines")
        prose[name] = list(visible_lines(body))

    count = check_catalogue(prose.get(MAP, []), paths, errors)
    sections = {name: anchors(lines) for name, lines in prose.items()}
    linked = {name: set() for name in prose}
    folders = {str(d) for path in paths for d in PurePosixPath(path).parents}
    fragments = 0
    for name, lines in prose.items():
        for number, line in lines:
            for match in LINK.finditer(without_code(line)):
                url = urlsplit(match[1] or match[2])
                if url.scheme or url.netloc:
                    continue
                href = unquote(url.path)
                target = name if not href else posixpath.normpath(
                    posixpath.join(posixpath.dirname(name), href)
                )
                where = f"{name}:{number}"
                if target == ".." or target.startswith(("../", "/")):
                    errors.append(f"{where}: outside repo {href}")
                    continue
                if target in folders:
                    if not url.fragment:
                        continue
                    target = posixpath.normpath(target + "/README.md")
                if target not in paths:
                    errors.append(f"{where}: missing {href or target}")
                    continue
                linked[name].add(target)
                if url.fragment and target in sections:
                    fragments += 1
                    fragment = unquote(url.fragment)
                    if fragment not in sections[target]:
                        errors.append(f"{where}: missing fragment #{fragment} in {target}")

    for name in documents:
        if name.startswith("docs/"):
            index = index_for(name)
            if index not in linked:
                errors.append(f"{name}: missing index {index}")
            elif name != index and name not in linked[index]:
                errors.append(f"{name}: not listed in {index}")
    print(f"{len(documents)} Markdown files, {fragments} fragments, {count} catalogue entries,"
          f" {len(errors)} issues")
    for error in errors:
        print(error)
    return bool(errors)


if __name__ == "__main__":
    sys.exit(main())
