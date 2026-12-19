"""Pin one STT engine for each turn, including wake and manual input."""
import json
import logging
import os
from pathlib import Path
import socket
import struct
import subprocess
import threading
import time

from modules.paths import CONVERSATION, STT_LIBS, STT_MODELS, WHISPER_MODEL
from .audio import Capture

LOG = logging.getLogger("lux.stt")
FILES = {"base": WHISPER_MODEL, "q8": STT_MODELS / "q8/ggml-base-q8_0.bin",
         "hitz8": STT_MODELS / "hitz8/ggml-model.bin"}


def selected():
    try:
        name = (CONVERSATION / "stt").read_text().strip()
    except FileNotFoundError:
        return "base"
    if name not in FILES and name not in ("fast", "surus"):
        raise ValueError("Modelo de escucha desconocido")
    return name


class Engines:
    def __init__(self, threads):
        self.threads = threads
        self.lock = threading.Lock()
        self.closed = threading.Event()
        self.process = self.channel = self.name = None

    def close(self):
        if self.channel:
            self.channel.close()
        if self.process:
            self.process.kill()
            self.process.wait()
        self.process = self.channel = self.name = None

    def switch(self, name):
        if self.name == name and (not self.process or self.process.poll() is None):
            return
        self.close()
        if name not in FILES:
            self.channel, child = socket.socketpair()
            self.channel.settimeout(120)
            with child:
                self.process = subprocess.Popen(
                    ["python3", "-BS", Path(__file__).with_name("inference.py"),
                     STT_LIBS, STT_MODELS / name, str(self.threads)],
                    stdin=child, stdout=child,
                    env=dict(os.environ, HF_HUB_OFFLINE="1", OPENBLAS_NUM_THREADS="1"))
        self.name = name
        LOG.info("STT seleccionado %s", name)

    def watch(self):
        while not self.closed.wait(1):
            if self.lock.acquire(False):
                try:
                    self.switch(selected())
                except Exception:
                    LOG.exception("Error preparando STT")
                finally:
                    self.lock.release()

    def __enter__(self):
        self.monitor = threading.Thread(target=self.watch, daemon=True)
        self.monitor.start()
        return self

    def __exit__(self, *args):
        self.closed.set()
        self.monitor.join()
        self.close()


class ResidentCapture(Capture):
    def __init__(self, device, engines, name):
        super().__init__(device)
        self.engines = engines
        self.name = name
        self.finished = threading.Event()
        self.cancelled = threading.Event()
        self.error = self.text = None
        self.reader = threading.Thread(target=self.feed, daemon=True)
        self.reader.start()

    def feed(self):
        with self.engines.lock:
            try:
                self.engines.switch(self.name)
                channel = self.engines.channel
                offset = 0
                while True:
                    final = self.finished.is_set()
                    if self.cancelled.is_set():
                        self.engines.close()
                        return
                    if self.samples.exists():
                        with self.samples.open("rb") as source:
                            source.seek(offset)
                            while data := source.read(65536):
                                data = data[:len(data)//2*2]
                                if not data:
                                    break
                                channel.sendall(struct.pack("<I", len(data)) + data)
                                offset += len(data)
                    if final:
                        break
                    self.finished.wait(.032 if self.name == "surus" else .25)
                channel.sendall(bytes(4))
                with channel.makefile("rb") as response:
                    self.text = json.loads(response.readline())
            except Exception as exc:
                self.error = exc
                self.engines.close()

    def stop(self):
        try:
            super().stop()
        except Exception:
            self.cancelled.set()
            raise
        finally:
            self.finished.set()
            self.reader.join()

    def cleanup(self):
        self.cancelled.set()
        super().cleanup()

    def transcript(self):
        if self.error:
            raise RuntimeError("Falló el reconocimiento de voz") from self.error
        return self.text
