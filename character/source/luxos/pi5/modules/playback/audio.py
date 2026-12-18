import logging
from pathlib import Path
import subprocess
import time
import wave


LOG = logging.getLogger("lux.reproduccion")
TTS = Path.home() / ".local/share/lux-tts"


def speech_options(playback):
    return {name: playback[name] for name in ("voice", "volume") if name in playback}


def synthesize(phrase, output, *, voice="es_ES-sharvard-medium"):
    subprocess.run(
        [str(TTS / "venv/bin/python"), "-m", "piper", "--data-dir", str(TTS / "voices"),
         "-m", voice, "-f", str(output), "--", phrase],
        check=True, timeout=max(30, len(phrase) / 35), stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def selected_voice(voice="es_ES-sharvard-medium"):
    try:
        selected = (Path.home() / ".config/lux-os/classic-voice").read_text().strip()
        if selected in ("es_ES-sharvard-medium", "es_ES-carlfm-x_low"):
            voice = selected
    except FileNotFoundError:
        pass
    return voice


def speak(phrase, scratch, released_at=None, *, voice="es_ES-sharvard-medium", volume=0.60, render=None):
    output = scratch / "respuesta.wav"
    start = time.monotonic()
    (render or synthesize)(phrase, output, voice=selected_voice(voice))
    LOG.info("Piper generó el archivo en %.2f s", time.monotonic() - start)
    if released_at is not None:
        LOG.info("Reproducción a %.2f s desde la suelta", time.monotonic() - released_at)
    play(output, volume=volume)


def play(output, *, volume=0.60):
    with wave.open(str(output), "rb") as clip:
        duration = clip.getnframes() / clip.getframerate()
    LOG.info("Reproduciendo %.1f s de audio", duration)
    subprocess.run(["pw-play", f"--volume={volume}", str(output)], check=True, timeout=duration + 20)
    LOG.info("Reproducción terminada")
