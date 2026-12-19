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


def wake_mode(directory):
    try:
        mode = (directory / "wake").read_text(encoding="utf8").strip()
    except FileNotFoundError:
        return "off"
    return mode if mode in {"on", "test"} else "off"


PAUSES = (1000, 1500, 1750, 2000, 3000, 4000, 5000)


def pause_ms(directory):
    try:
        value = int((directory / "pause_ms").read_text(encoding="utf8"))
    except (OSError, ValueError):
        return 1000
    return value if value in PAUSES else 1000


WINDOWS = (0, 5, 10, 15, 20, 30, 45, 60)


def follow_seconds(directory):
    try:
        seconds = int((directory / "follow").read_text(encoding="utf8"))
    except (FileNotFoundError, ValueError):
        return 0
    return seconds if seconds in WINDOWS else 0


if __name__ == "__main__":
    import json
    import argparse
    from modules.paths import CONVERSATION

    parser = argparse.ArgumentParser()
    parser.add_argument("wake", choices=("status", "off", "test", "on"))
    parser.add_argument("--follow", type=int, choices=WINDOWS)
    parser.add_argument("--pause", type=int, choices=PAUSES)
    args = parser.parse_args()
    if args.wake != "status":
        write_setting(CONVERSATION / "wake", args.wake)
    if args.follow is not None:
        write_setting(CONVERSATION / "follow", str(args.follow))
    if args.pause is not None:
        write_setting(CONVERSATION / "pause_ms", str(args.pause))
    print(json.dumps(dict(pauseMs=pause_ms(CONVERSATION), wake=wake_mode(CONVERSATION), follow=follow_seconds(CONVERSATION))))
