import json
import logging
from pathlib import Path
import subprocess
import time
import wave

from modules.paths import CONVERSATION, PIPER, VOICES, TTS_MODELS


LOG = logging.getLogger("lux.reproduccion")


def speech_options(playback):
    return {name: playback[name] for name in ("voice", "volume") if name in playback}


def synthesize(phrase, output, *, voice="es_ES-sharvard-medium"):
    if "/" in voice:
        from modules.conversation.resident import Resident
        worker = Resident(lambda: voice)
        try:
            return worker.render(phrase, output, voice=voice)
        finally:
            worker.stop()
    subprocess.run(
        [str(PIPER), "-m", "piper", "--data-dir", str(VOICES),
         "-m", voice, "-f", str(output), "--", phrase],
        check=True, timeout=max(30, len(phrase) / 35), stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def catalog(group):
    try:
        return json.loads((TTS_MODELS / "catalog.json").read_text())[group]
    except (OSError, KeyError, ValueError):
        return {}


def notice_voice():
    try:
        key = (CONVERSATION / "notice").read_text().strip()
        if key in catalog("notices"):
            return key
    except OSError:
        pass
    return "auto"


def notice_path(key, phrase):
    index = ("Dime", "Hasta luego.", "Activado", "Desactivado").index(phrase)
    return TTS_MODELS / f"{key}-{index}.wav"


def selected_voice(voice="es_ES-sharvard-medium"):
    try:
        selected = (CONVERSATION / "voice").read_text().strip()
        if selected in ("es_ES-sharvard-medium", "es_ES-carlfm-x_low") or selected in catalog("voices"):
            voice = selected
    except FileNotFoundError:
        pass
    return voice


def speak(phrase, scratch, released_at=None, *, voice="es_ES-sharvard-medium", volume=0.60, render=None, notice=False):
    output = scratch / "respuesta.wav"
    start = time.monotonic()
    selected = selected_voice(voice)
    if notice:
        key = notice_voice()
        if key != "auto":
            return play(notice_path(key, phrase), volume=volume)
        if "/" in selected:
            selected, render = voice, None
    (render or synthesize)(phrase, output, voice=selected)
    LOG.info("TTS generó el archivo en %.2f s", time.monotonic() - start)
    if released_at is not None:
        LOG.info("Reproducción a %.2f s desde la suelta", time.monotonic() - released_at)
    play(output, volume=volume)


def play(output, *, volume=0.60):
    with wave.open(str(output), "rb") as clip:
        duration = clip.getnframes() / clip.getframerate()
    LOG.info("Reproduciendo %.1f s de audio", duration)
    subprocess.run(["pw-play", f"--volume={volume}", str(output)], check=True, timeout=duration + 20)
    LOG.info("Reproducción terminada")
