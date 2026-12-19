"""Send a controlled build context from the PC, never the working tree or private files."""
import argparse
import base64
import hashlib
import io
from pathlib import Path
import shlex
import subprocess
import sys
import tarfile

SOURCE = Path(__file__).resolve().parents[2]
SCOPE = ("luxos/pi5", "luxos/web", "tests/pi5", "tests/web", "tests/deploy",
         "deploy/pi5", "deploy/web/lux-web.service", "deploy/pico/link.py",
         "experiments/desktop/voice/lux-dice")
RECEIVE = """
import hashlib,io,os,subprocess,sys,tarfile,tempfile
from pathlib import Path
os.umask(0o077)
os.environ.update(PYTHONDONTWRITEBYTECODE="1",ASTRO_TELEMETRY_DISABLED="1")
root=Path.home()/"Lux"
for dest in (root,root/"tmp",root/"tmp/deployment"):
    if dest.is_symlink() or dest.resolve()!=dest: raise RuntimeError("Unsafe workspace")
    dest.mkdir(exist_ok=True,mode=0o700)
    if dest.stat().st_mode & 0o077: raise RuntimeError("Expected private directory")
payload=sys.stdin.buffer.read()
if hashlib.sha256(payload).hexdigest()!=sys.argv[1]: raise RuntimeError("Transfer mismatch")
with tempfile.TemporaryDirectory(dir=dest,prefix="source-") as work:
    os.chdir(work)
    os.environ["TMPDIR"]=work
    with tarfile.open(fileobj=io.BytesIO(payload),mode="r:gz") as archive:
        for member in archive:
            if not member.isfile(): raise RuntimeError("Unexpected entry")
            archive.extract(member,path=work,filter="data")
    args=sys.argv[2:]
    code=subprocess.run(["python3","-m","unittest","discover","-s","tests/deploy"]).returncode
    if not code:
        if args[0]=="tts-assets":
            command=["python3","deploy/pi5/tts_assets.py"]
        elif args[0]=="stt-assets":
            command=["python3","deploy/pi5/stt_assets.py"]
        elif args[0]=="wake-assets":
            command=["python3","deploy/pi5/wake_assets.py"]
        elif args[0]=="bootstrap":
            command=["bash","deploy/pi5/install-dependencies.sh",*args[1:]]
        elif args[0] in ("migrate","archive"):
            command=["python3","deploy/pi5/migrate_legacy.py",*args]
        else:
            command=["python3","deploy/pi5/deploy.py",*args]
        code=subprocess.run(command).returncode
sys.exit(code)
"""


def send(paths, args):
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w:gz") as archive:
        for name in paths:
            src = SOURCE / name
            if (src.resolve() != src or not src.is_file() or
                    not any(src.is_relative_to(SOURCE / p) for p in SCOPE)):
                raise ValueError(f"Unexpected source {name}")
            archive.add(src, name, recursive=False)
    payload = stream.getvalue()
    code = "import base64;exec(base64.b64decode('" + base64.b64encode(RECEIVE.encode()).decode() + "'))"
    command = shlex.join(["python3", "-c", code, hashlib.sha256(payload).hexdigest(), *args])
    result = subprocess.run(["ssh", "-T", "-o", "BatchMode=yes", "-o", "ConnectTimeout=8",
                    "-i", str(Path.home() / ".ssh/pi5_ed25519"), "destino@lux.local", command],
                   input=payload)
    if result.returncode:
        raise SystemExit(result.returncode)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["tts-assets", "stt-assets", "wake-assets", "bootstrap", "check", "prepare", "deploy"])
    parser.add_argument("--from-legacy", action="store_true")
    args = parser.parse_args()
    if args.from_legacy and args.action != "bootstrap":
        parser.error("--from-legacy only applies to bootstrap")
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=SOURCE)
    if args.action != "check" and git("status", "--porcelain", "--untracked-files=all", "--", *SCOPE):
        parser.error("Commit the reviewed deployment inputs first")
    for tool in (["tools/check_docs.py"], ["character/tools/sync_sources.py", "--check"],
                 ["deploy/pi5/audit.py", "--source"]):
        subprocess.run([sys.executable, *tool], cwd=SOURCE, check=True)
    revision = git("rev-parse", "HEAD").decode().strip()
    paths = git("ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", *SCOPE).decode().split("\0")
    options = ["--from-legacy"] if args.from_legacy else []
    if args.action == "deploy":
        subprocess.run([sys.executable, "character/tools/snapshot_pi.py", "--state-only"], cwd=SOURCE, check=True)
    send(filter(None, paths), [args.action, *(options if args.action == "bootstrap" else [revision])])


if __name__ == "__main__":
    main()
