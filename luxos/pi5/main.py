import sys
sys.dont_write_bytecode = True

import argparse
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
import importlib
import json
import logging
from pathlib import Path
import signal
import subprocess
from threading import Event
import tomllib

from modules.conversation.preference import MODES, read_mode, read_preference, write_mode, write_preference
from modules.paths import CONFIG

DEFAULT_CONFIG = CONFIG / "config.toml"


def load_config(path):
    with path.open("rb") as source:
        return tomllib.load(source)


def conversation_enabled(config_path):
    return read_preference(config_path) is True


def effective_mode():
    import os
    import socket
    try:
        path = Path(os.environ["XDG_RUNTIME_DIR"]) / "lux-voice/control.sock"
        with socket.socket(socket.AF_UNIX) as channel:
            channel.settimeout(.5)
            channel.connect(str(path))
            channel.sendall(b'["status",""]\n')
            with channel.makefile("rb") as stream:
                return json.loads(stream.readline(4096))["mode"]
    except (KeyError, OSError, ValueError, AttributeError):
        return None


def control_conversation(config_path, settings, change):
    if change in {"status", "check"}:
        enabled = conversation_enabled(config_path)
        if change == "check":
            raise SystemExit(0 if enabled else 1)
        print(json.dumps({"enabled": enabled, "mode": read_mode(config_path), "effective": effective_mode()}))
        return

    import fcntl

    (config_path.parent / "conversation").mkdir(exist_ok=True, mode=0o700)
    with (config_path.parent / "conversation/control.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        mode = read_mode(config_path)
        if change in MODES:
            enabled = conversation_enabled(config_path)
            if change != mode:
                write_mode(config_path, change)
                mode = change
            if enabled and effective_mode() != mode:
                subprocess.run(["systemctl", "--user", "restart", "lux-voice.service"], check=True, timeout=30)
        else:
            enabled = change == "on"
            write_preference(config_path, enabled)
            command = "start" if enabled else "stop"
            subprocess.run(["systemctl", "--user", command, "lux-voice.service"], check=True, timeout=30)
    applied = effective_mode()
    if enabled and change in MODES:
        import time
        until = time.monotonic() + 4
        while applied != mode and time.monotonic() < until:
            time.sleep(.1)
            applied = effective_mode()
        if applied != mode:
            raise RuntimeError("No se pudo aplicar el modo solicitado")
    print(json.dumps({"enabled": enabled, "mode": mode, "effective": applied}))


def run_modules(selected, config):
    stop = Event()

    def request_stop(_signal, _frame):
        stop.set()

    targets = {}
    for name, settings in selected.items():
        module_path, separator, function_name = settings["entrypoint"].partition(":")
        if not separator or not module_path.startswith(f"modules.{name}."):
            raise ValueError(f"{name}: entrypoint must point inside modules.{name}")
        targets[name] = getattr(importlib.import_module(module_path), function_name)

    signal.signal(signal.SIGTERM, request_stop)
    signal.signal(signal.SIGINT, request_stop)
    with ThreadPoolExecutor(max_workers=len(targets), thread_name_prefix="lux") as workers:
        pending = {
            workers.submit(target, selected[name], config, stop): name
            for name, target in targets.items()
        }
        try:
            while pending and not stop.is_set():
                done, _ = wait(pending, timeout=0.25, return_when=FIRST_COMPLETED)
                for task in done:
                    name = pending.pop(task)
                    task.result()
                    if not stop.is_set():
                        raise RuntimeError(f"El módulo {name} terminó inesperadamente")
        finally:
            stop.set()


def main():
    parser = argparse.ArgumentParser(description="Lux OS")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--list", action="store_true", help="Mostrar los módulos sin iniciarlos")
    action.add_argument("--conversation", choices=("status", "check", "on", "off", *MODES), help="Consultar o cambiar la preferencia de voz")
    action.add_argument("--module", action="append", metavar="NAME", help="Ejecutar solo los módulos elegidos")
    action.add_argument("--exclude-module", action="append", metavar="NAME", help="Omitir un módulo gestionado por otro servicio")
    action.add_argument("--say", metavar="TEXT", help="Decir una frase con Piper")
    action.add_argument("--play", type=Path, metavar="WAV", help="Reproducir un archivo WAV")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    config = load_config(args.config)
    modules = config.get("modules", {})
    conversation = modules.get("conversation")
    if args.conversation:
        if conversation is None or (args.conversation not in {"check", "status"} and args.config != DEFAULT_CONFIG):
            parser.error("El ajuste de voz requiere el módulo de conversación y la configuración instalada.")
        control_conversation(args.config, conversation, args.conversation)
        return
    playback = config.get("playback", {})
    if args.say is not None:
        from tempfile import TemporaryDirectory

        from modules.playback.audio import speak, speech_options

        with TemporaryDirectory(prefix="lux-speech-") as directory:
            speak(args.say, Path(directory), **speech_options(playback))
        return
    if args.play:
        from modules.playback.audio import play

        play(args.play, volume=playback.get("volume", 0.60))
        return
    excluded = set(args.exclude_module or [])
    preference = conversation_enabled(args.config) if conversation is not None and "conversation" not in excluded else None
    if conversation is not None:
        conversation["enabled"] = preference is True
    if args.list:
        for name, settings in modules.items():
            print(f"{name}: {'activo' if settings.get('enabled', False) else 'inactivo'}")
        return
    if args.module and (unknown := set(args.module) - modules.keys()):
        parser.error(f"Módulos desconocidos: {', '.join(sorted(unknown))}")
    if preference is False and args.module and "conversation" in args.module:
        parser.error("La conversación está desactivada en Configuración.")
    selected = {
        name: config for name, config in modules.items()
        if name in args.module
    } if args.module else {
        name: config for name, config in modules.items()
        if name not in excluded and config.get("enabled", False)
    }
    if "conversation" in selected and read_mode(args.config) == "live":
        conversation["entrypoint"] = "modules.conversation.live:run"
    if not selected:
        logging.info("No hay módulos activos")
        return
    run_modules(selected, config)


if __name__ == "__main__":
    main()
