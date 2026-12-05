"""Play one WAV message received on SSH standard input."""

import io
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import wave

from .audio import play


MAX_SECONDS = 60
MAX_RATE = 96000
MAX_BYTES = MAX_SECONDS * MAX_RATE * 2 + 4096


def validate(data):
    if len(data) > MAX_BYTES:
        raise ValueError("El mensaje supera el tamaño permitido.")
    with wave.open(io.BytesIO(data), "rb") as clip:
        rate = clip.getframerate()
        frames = clip.getnframes()
        if clip.getnchannels() != 1 or clip.getsampwidth() != 2 or not 8000 <= rate <= MAX_RATE:
            raise ValueError("Se necesita un WAV mono PCM de 16 bits.")
        if not 0 < frames <= rate * MAX_SECONDS or len(clip.readframes(frames)) != frames * 2:
            raise ValueError("El WAV está incompleto o dura más de 60 segundos.")


def main():
    try:
        data = sys.stdin.buffer.read(MAX_BYTES + 1)
        validate(data)
        with TemporaryDirectory(prefix="lux-message-") as directory:
            path = Path(directory) / "message.wav"
            path.write_bytes(data)
            play(path)
    except (ValueError, wave.Error, EOFError, OSError, subprocess.SubprocessError) as error:
        print(f"No se pudo reproducir el mensaje: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
