"""Responses SSE and ordered speech. SQLite remains on the dialogue thread."""
from concurrent.futures import ThreadPoolExecutor
import json
import logging
import queue
import os
import select
import re
import subprocess
import threading
import time
import wave

from modules.playback.audio import selected_voice

LOG = logging.getLogger("lux.stream")


def events(source):
    data = []
    for line in source:
        line = line.decode("utf-8").rstrip("\r\n")
        if line.startswith("data:"):
            data.append(line[5:].lstrip())
        elif not line and data:
            yield json.loads("\n".join(data))
            data.clear()


def interruptible(source, stop, seconds=120):
    """Bound even a peer that trickles bytes without completing an event."""
    items = queue.Queue(16)
    closed = threading.Event()

    def send(item):
        while not closed.is_set():
            try:
                items.put(item, timeout=.1)
                return
            except queue.Full:
                pass

    def read():
        try:
            for event in events(source):
                if closed.is_set():
                    break
                send(event)
        except Exception as error:
            send(error)
        finally:
            send(None)

    deadline = time.monotonic() + seconds
    reader = threading.Thread(target=read, daemon=True)
    reader.start()
    try:
        while not stop.is_set() and time.monotonic() < deadline:
            try:
                item = items.get(timeout=.1)
            except queue.Empty:
                continue
            if item is None:
                return
            if isinstance(item, Exception):
                raise item
            yield item
        # Unblock the HTTP reader before leaving urlopen's context.
        import socket
        transport = getattr(getattr(getattr(source, "fp", None), "raw", None), "_sock", None)
        if transport:
            try:
                transport.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
        raise TimeoutError("Flujo interrumpido")
    finally:
        closed.set()
        reader.join(.2)


def receive(source, speech):
    prior = None
    for event in interruptible(source, speech.stop):
        kind = event.get("type")
        if kind in {"response.output_text.delta", "response.refusal.delta"}:
            part = event.get("output_index"), event.get("content_index")
            if prior is not None and prior != part:
                speech.feed(" ")
            speech.feed(event["delta"])
            prior = part
        elif kind in {"response.completed", "response.incomplete"}:
            result = event["response"]
            usage = result.get("usage") or {}
            LOG.info("Respuesta %s entrada=%s salida=%s", kind, usage.get("input_tokens"), usage.get("output_tokens"))
            return result
        elif kind in {"response.failed", "error"}:
            raise RuntimeError("Respuesta fallida")
    raise RuntimeError("Fin prematuro de respuesta")


def split(text):
    for match in re.finditer(r'([.!?…]+[»”"]?|[,;:])\s+|\n+', text):
        prefix = text[:match.end()].strip()
        if not prefix or re.search(r"(?i)\b(?:sr|sra|dr|dra|etc|ej|ud|[a-z])\.$", prefix):
            continue
        if match.group(1) in (",", ";", ":") and len(prefix.split()) < 12:
            continue
        return prefix, text[match.end():]
    return None


def output(rate, volume):
    return subprocess.Popen(["pw-cat", "--playback", "--raw", "--rate", str(rate),
                             "--channels", "1", "--format", "s16", "--volume", str(volume), "-"],
                            stdin=subprocess.PIPE, bufsize=0)


class Speech:
    def __init__(self, path, released, stop, render, voice="es_ES-sharvard-medium",
                 volume=.6, sink=output):
        self.path = path / "speech.wav"
        self.voice = selected_voice(voice)
        self.volume, self.render, self.sink = volume, render, sink
        self.stop, self.released = stop, released
        self.buffer = ""
        self.started = False
        self.diverged = False
        self.written = 0
        self.segments = 0
        self.sent = ""
        self.first_delta = True
        self.chunks = queue.SimpleQueue()
        self.audio = queue.Queue(2)
        self.abort = threading.Event()
        self.pool = ThreadPoolExecutor(2)
        self.reader = self.pool.submit(self.consume)
        self.writer = self.pool.submit(self.produce)

    def feed(self, delta):
        if self.first_delta:
            self.first_delta = False
            LOG.info("Primer texto +%.3fs", time.monotonic()-self.released)
        self.buffer += delta
        while pair := split(self.buffer):
            sentence, self.buffer = pair
            self.enqueue(sentence)

    def enqueue(self, text):
        if text.strip():
            if not self.started:
                LOG.info("Primera frase +%.3fs", time.monotonic()-self.released)
            self.started = True
            self.sent += text + " "
            self.chunks.put(text.strip())

    def finish(self, answer):
        # The final response is canonical. Never replay a spoken prefix.
        already = self.sent.split()
        words = answer.split()
        def compare(parts):
            return [w.strip(".,!?¿¡:…").casefold() for w in parts]
        if compare(words[:len(already)]) != compare(already):
            self.diverged = True
            self.enqueue("La respuesta ha cambiado. Puedes decir reintenta para oírla completa.")
            LOG.warning("Diferencia entre texto progresivo y final")
        else:
            self.enqueue(" ".join(words[len(already):]))

    def put(self, item):
        while not self.abort.is_set() and not self.stop.is_set():
            try:
                self.audio.put(item, timeout=.1)
                return
            except queue.Full:
                continue

    def produce(self):
        try:
            while not self.abort.is_set() and not self.stop.is_set():
                try:
                    text = self.chunks.get(timeout=.1)
                except queue.Empty:
                    continue
                if text is None:
                    break
                start = time.monotonic()
                self.render(text, self.path, voice=self.voice)
                self.segments += 1
                LOG.info("Piper frase %d %.3fs", self.segments, time.monotonic()-start)
                with wave.open(str(self.path)) as clip:
                    if clip.getnchannels() != 1 or clip.getsampwidth() != 2:
                        raise ValueError("Formato PCM inesperado")
                    self.put((clip.getframerate(), clip.readframes(clip.getnframes())))
        finally:
            self.put(None)

    def write(self, pipe, pcm, rate):
        view = memoryview(pcm)
        deadline = time.monotonic() + 20 + len(pcm) / (rate * 2)
        while view:
            if self.stop.is_set() or self.abort.is_set():
                return
            if time.monotonic() > deadline:
                raise TimeoutError("PipeWire no consume audio")
            if select.select([], [pipe], [], .2)[1]:
                n = os.write(pipe.fileno(), view[:4096])
                if not n:
                    raise BrokenPipeError()
                view = view[n:]

    def consume(self):
        proc = None
        try:
            while not self.abort.is_set() and not self.stop.is_set():
                try:
                    item = self.audio.get(timeout=.1)
                except queue.Empty:
                    continue
                if item is None:
                    break
                rate, pcm = item
                if proc is None:
                    proc = self.sink(rate, self.volume)
                    LOG.info("Primer envío PCM +%.3fs", time.monotonic()-self.released)
                self.write(proc.stdin, pcm, rate)
                if not self.stop.is_set():
                    self.written += 1
            if proc and not self.abort.is_set() and not self.stop.is_set():
                proc.stdin.close()
                if proc.wait(timeout=20):
                    raise OSError("Error de salida")
        finally:
            self.abort.set()
            if proc and proc.poll() is None:
                proc.kill()
                proc.wait()

    def __enter__(self):
        return self

    def __exit__(self, kind, value, trace):
        if kind:
            self.abort.set()
        self.chunks.put(None)
        self.pool.shutdown()
        self.writer.result()
        self.reader.result()
        LOG.info("Salida terminada +%.3fs", time.monotonic()-self.released)
