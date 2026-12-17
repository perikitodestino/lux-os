"""Run one speaker check. Parent closes stdin on stop or exit."""
import os
import select
import subprocess
import sys
import time
from pathlib import Path


def play(sink):
    def mixer(*args):
        return subprocess.check_output(
            ["wpctl", args[0], sink, *args[1:]], text=True, timeout=2,
            env=dict(os.environ, LC_ALL="C")
        ).strip()

    track = Path.home() / ".local/share/lux-media/test.mp3"
    if not track.is_file():
        raise FileNotFoundError(track)
    serial = next(line.split('"')[1] for line in mixer("inspect").splitlines()
                  if "object.serial =" in line)
    previous = mixer("get-volume")
    volume = str(float(previous.split()[1]))
    muted = "[MUTED]" in previous
    def apply(level, silence):
        for _ in range(3):
            if silence:
                mixer("set-mute", "1")
            mixer("set-volume", level)
            if not silence:
                mixer("set-mute", "0")
            time.sleep(0.1)
            current = mixer("get-volume")
            if float(current.split()[1]) == float(level) and ("[MUTED]" in current) == silence:
                return
        raise RuntimeError("Mixer did not apply the requested state")

    try:
        apply("0.5", False)
        with subprocess.Popen(["pw-play", "--target", serial, str(track)],
                              stdin=subprocess.DEVNULL) as player:
            while player.poll() is None:
                if select.select([sys.stdin], [], [], 0.1)[0]:
                    player.terminate()
                    try:
                        player.wait(timeout=1)
                    except subprocess.TimeoutExpired:
                        player.kill()
                    return
            if player.returncode:
                raise RuntimeError("Playback failed")
    finally:
        apply(volume, muted)


if __name__ == "__main__":
    play(sys.argv[1])
