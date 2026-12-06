import os
from tempfile import NamedTemporaryFile


def read_preference(config_path):
    try:
        value = config_path.with_name("conversation-enabled").read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return None
    if value not in {"on", "off"}:
        raise ValueError("El ajuste de conversación debe ser on u off.")
    return value == "on"


def write_preference(config_path, enabled):
    path = config_path.with_name("conversation-enabled")
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as pending:
        try:
            pending.write("on\n" if enabled else "off\n")
            pending.close()
            os.replace(pending.name, path)
        finally:
            if os.path.exists(pending.name):
                os.unlink(pending.name)
