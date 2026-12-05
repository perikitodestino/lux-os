import argparse
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
import importlib
import logging
from pathlib import Path
import signal
from threading import Event
import tomllib


DEFAULT_CONFIG = Path.home() / ".config/lux-os/config.toml"


def load_config(path):
    with path.open("rb") as source:
        return tomllib.load(source)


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
    action.add_argument("--module", action="append", metavar="NAME", help="Ejecutar solo los módulos elegidos")
    action.add_argument("--say", metavar="TEXT", help="Decir una frase con Piper")
    action.add_argument("--play", type=Path, metavar="WAV", help="Reproducir un archivo WAV")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    config = load_config(args.config)
    modules = config.get("modules", {})
    if args.list:
        for name, config in modules.items():
            print(f"{name}: {'activo' if config.get('enabled', False) else 'inactivo'}")
        return
    playback = config.get("playback", {})
    if args.say is not None:
        from tempfile import TemporaryDirectory

        from modules.playback.audio import speak

        with TemporaryDirectory(prefix="lux-speech-") as directory:
            speak(args.say, Path(directory), **playback)
        return
    if args.play:
        from modules.playback.audio import play

        play(args.play, volume=playback.get("volume", 0.60))
        return
    if args.module and (unknown := set(args.module) - modules.keys()):
        parser.error(f"Módulos desconocidos: {', '.join(sorted(unknown))}")
    selected = {
        name: config for name, config in modules.items()
        if name in args.module
    } if args.module else {
        name: config for name, config in modules.items()
        if config.get("enabled", False)
    }
    if not selected:
        parser.error("No hay módulos seleccionados")
    run_modules(selected, config)


if __name__ == "__main__":
    main()
