"""LuxOS clap automation. The bench reader remains the sole owner of USB."""
import asyncio
import json
import os
from pathlib import Path
from threading import Event
import time

from modules.paths import CONFIG, SECRETS
from .claps import ClapDetector
from .govee import Bulb, GoveeError


def valid_threshold(value):
    return type(value) is int and 500 <= value <= 65500 and value % 100 == 0


class Automation:
    def __init__(self, directory, secrets=None):
        self.preferences = directory / "claps.json"
        self.detector = ClapDetector()
        self.threshold = 5000
        self.enabled = False
        self.configured = False
        self.live = False
        self.cancelled = Event()
        self.busy = False
        self.until = 0
        self.message = ""
        self.last_pair = None
        self.power = None
        self.bulb = None
        self.job = None
        self.manual = False
        try:
            secret = json.loads(((secrets or directory) / "govee.json").read_text())
            self.bulb = Bulb(secret["key"], secret["device"])
        except (OSError, ValueError, KeyError, TypeError):
            pass
        try:
            saved = json.loads(self.preferences.read_text())
            if valid_threshold(saved["threshold"]):
                self.threshold = saved["threshold"]
                self.enabled = saved.get("enabled") is True and self.bulb is not None
                self.configured = True
        except (OSError, ValueError, KeyError, TypeError):
            pass

    def change(self, command):
        if command == {"reset": True}:
            self.detector = ClapDetector()
            self.last_pair = None
            self.message = ""
            return
        if not isinstance(command, dict) or len(command) != 1:
            raise ValueError
        field, value = next(iter(command.items()))
        if field == "initial" and self.configured:
            return
        if field in ("threshold", "initial") and valid_threshold(value):
            threshold, enabled = value, self.enabled
        elif field == "enabled" and isinstance(value, bool) and (not value or self.bulb):
            threshold, enabled = self.threshold, value
        else:
            raise ValueError
        temp = self.preferences.with_suffix(".tmp")
        temp.write_text(json.dumps({"threshold": threshold, "enabled": enabled}))
        temp.replace(self.preferences)
        self.threshold, self.enabled = threshold, enabled
        self.configured = True
        self.detector.reset_sequence()
        if not enabled and not self.manual:
            self.cancelled.set()

    def status(self):
        return {
            "threshold": self.threshold, "enabled": self.enabled, "configured": self.configured,
            "available": self.bulb is not None, "live": self.live, "busy": self.busy,
            "hits": self.detector.hits, "pairs": self.detector.pairs,
            "waiting": self.detector.first is not None,
            "lastPair": self.last_pair, "message": self.message, "power": self.power,
        }

    async def serve(self, reader, writer):
        try:
            line = await asyncio.wait_for(reader.readline(), timeout=1)
            command = json.loads(line)
            if command == {"toggle": True}:
                if not self.bulb or self.busy:
                    raise ValueError
                self.cancelled = Event()
                self.manual = True
                self.busy = True
                self.message = "Consultando Govee…"
                self.job = asyncio.create_task(self.switch())
            elif command != "status":
                self.change(command)
            reply = self.status()
        except (ValueError, OSError, asyncio.TimeoutError):
            reply = {"error": "No se pudo aplicar el ajuste."}
        try:
            writer.write(json.dumps(reply).encode() + b"\n")
            await writer.drain()
        finally:
            writer.close()

    async def switch(self):
        try:
            self.power = await asyncio.to_thread(self.bulb.toggle, self.cancelled)
            self.message = "Encendido confirmado" if self.power else "Apagado confirmado"
        except GoveeError as error:
            self.message = str(error)
            self.power = None
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            self.message = "No se pudo confirmar el estado con Govee."
            self.power = None
        finally:
            self.busy = False
            self.manual = False
            self.detector.reset_sequence()

    async def watch(self, source, stop):
        previous = None
        try:
            while not stop.is_set():
                await asyncio.sleep(.012 if self.live else .25)
                try:
                    sample = json.loads(source.read_text())
                    stamp = sample["timestamp"]
                    if not 0 <= time.time_ns() // 1_000_000 - stamp < 250:
                        raise ValueError
                    amplitude = sample["high"] - sample["low"]
                except (OSError, ValueError, TypeError, KeyError):
                    if self.live:
                        self.detector.reset_sequence()
                        if not self.manual:
                            self.cancelled.set()
                        self.live = False
                    continue
                self.live = True
                if stamp == previous:
                    continue
                previous = stamp
                if self.busy or time.monotonic() < self.until:
                    continue
                if not self.detector.feed(stamp, amplitude >= self.threshold):
                    continue
                self.last_pair = stamp
                if self.enabled:
                    self.cancelled = Event()
                    self.manual = False
                    self.busy = True
                    self.until = time.monotonic() + 3
                    self.message = "Consultando Govee…"
                    self.job = asyncio.create_task(self.switch())
                else:
                    self.message = "Doble palmada detectada"
        finally:
            self.cancelled.set()
            if self.job:
                await self.job


async def listen(stop):
    runtime = Path(os.environ["XDG_RUNTIME_DIR"])
    socket = runtime / "lux-claps.sock"
    automation = Automation(CONFIG / "sensors", SECRETS)
    server = await asyncio.start_unix_server(automation.serve, path=socket, limit=1024)
    socket.chmod(0o600)
    try:
        async with server:
            await automation.watch(runtime / "lux-sound/sound.json", stop)
    finally:
        socket.unlink(missing_ok=True)


def run(settings, config, stop):
    asyncio.run(listen(stop))
