"""Shared runtime layout. Release paths follow the running process, not a future switch."""
from pathlib import Path

HOME = Path.home() / "Lux"
RELEASE = Path(__file__).resolve().parents[2]
CONFIG = HOME / "config"
CONVERSATION = CONFIG / "conversation"
SECRETS = CONFIG / "secrets"
MEMORY = HOME / "character/memory"
PROFILE = HOME / "character/profile/profile.txt"
PIPER = HOME / "runtime/piper/venv/bin/python"
VOICES = HOME / "models/piper"
WHISPER = HOME / "runtime/whisper/bin/whisper-cli"
WHISPER_MODEL = HOME / "models/whisper/ggml-base.bin"

STT_MODELS = HOME / "models/whisper/stt-v1"
STT_LIBS = HOME / "runtime/whisper/stt-v1"
