import os
from tempfile import NamedTemporaryFile

MODES = ("classic", "live")


def read_preference(config_path):
    try:
        value = (config_path.parent / "conversation/enabled").read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return None
    if value not in {"on", "off"}:
        raise ValueError("El ajuste de conversación debe ser on u off.")
    return value == "on"


def write_preference(config_path, enabled):
    write_setting((config_path.parent / "conversation/enabled"), "on" if enabled else "off")


def read_mode(config_path):
    try:
        mode = (config_path.parent / "conversation/mode").read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return "classic"
    if mode not in MODES:
        raise ValueError("El modo de conversación debe ser classic o live.")
    return mode


def write_mode(config_path, mode):
    if mode not in MODES:
        raise ValueError("Modo de conversación desconocido.")
    write_setting((config_path.parent / "conversation/mode"), mode)


def write_setting(path, value):
    path.parent.mkdir(mode=0o700, exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as pending:
        try:
            pending.write(value + "\n")
            pending.close()
            os.replace(pending.name, path)
        finally:
            if os.path.exists(pending.name):
                os.unlink(pending.name)
