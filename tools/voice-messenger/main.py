import argparse
from dataclasses import dataclass
import io
from pathlib import Path
from queue import Empty, SimpleQueue
import subprocess
from threading import Lock, Thread
import time
import tkinter as tk
from tkinter import ttk
import wave

import sounddevice as sd


MAX_SECONDS = 60
REMOTE_COMMAND = 'cd "$HOME/Lux/luxos/current/pi5" && export TMPDIR="$HOME/Lux/tmp/speech" && exec /usr/bin/python3 -B -m modules.playback.message'


@dataclass(frozen=True)
class Microphone:
    index: int
    name: str
    backend: str
    rate: int

    @property
    def label(self):
        return f"{self.name}  ·  {self.backend}"


def list_microphones():
    backends = sd.query_hostapis()
    microphones = [
        Microphone(index, device["name"], backends[device["hostapi"]]["name"], int(device["default_samplerate"]))
        for index, device in enumerate(sd.query_devices()) if device["max_input_channels"]
    ]
    return sorted(microphones, key=lambda mic: (
        "blackshark" not in mic.name.casefold(), "WASAPI" not in mic.backend, mic.index,
    ))


def encode_wav(pcm, rate):
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as clip:
        clip.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        clip.writeframes(pcm)
    return buffer.getvalue()


def send_message(data, remote, key):
    if not key.is_file():
        raise RuntimeError(f"No se encuentra la clave SSH: {key}")
    result = subprocess.run(
        ["ssh.exe", "-T", "-o", "BatchMode=yes", "-o", "IdentitiesOnly=yes",
         "-o", "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=5",
         "-o", "ServerAliveInterval=10", "-o", "ServerAliveCountMax=2",
         "-i", str(key), remote, REMOTE_COMMAND],
        input=data, capture_output=True, timeout=100, creationflags=subprocess.CREATE_NO_WINDOW,
    )
    if result.returncode:
        reason = result.stderr.decode("utf-8", errors="replace").strip().splitlines()
        raise RuntimeError(reason[-1] if reason else f"SSH terminó con código {result.returncode}.")


class Messenger:
    def __init__(self, root, remote, key):
        self.root = root
        self.remote = remote
        self.key = key
        self.microphones = list_microphones()
        self.stream = None
        self.pcm = bytearray()
        self.lock = Lock()
        self.pending = None
        self.started_at = 0.0
        self.results = SimpleQueue()
        self.tick_timer = None

        root.title("Lux · Mensajes de voz")
        root.minsize(490, 310)
        root.configure(background="#10181e")
        root.protocol("WM_DELETE_WINDOW", self.close)
        styles = ttk.Style(root)
        styles.theme_use("clam")
        styles.configure("Lux.TFrame", background="#10181e")
        styles.configure("Lux.TLabel", background="#10181e", foreground="#dae7ec", font=("Segoe UI", 11))
        styles.configure("Heading.TLabel", background="#10181e", foreground="#eef6f8", font=("Segoe UI", 21, "bold"))
        styles.configure("Message.TButton", font=("Segoe UI", 12, "bold"), padding=(16, 10))
        styles.map("Message.TButton", background=[("disabled", "#2a3940"), ("active", "#98f4db"), ("!disabled", "#72e8c9")])
        styles.map("Message.TButton", foreground=[("disabled", "#a3afb4"), ("!disabled", "#10201e")])

        panel = ttk.Frame(root, style="Lux.TFrame", padding=(24, 21))
        panel.pack(fill="both", expand=True)
        ttk.Label(panel, text="Mensaje de voz", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(panel, text="Micrófono", style="Lux.TLabel").pack(anchor="w", pady=(16, 5))
        self.device = ttk.Combobox(panel, state="readonly", values=[mic.label for mic in self.microphones], font=("Segoe UI", 10))
        self.device.pack(fill="x")
        if self.microphones:
            self.device.current(0)
        actions = ttk.Frame(panel, style="Lux.TFrame")
        actions.pack(fill="x", pady=(18, 12))
        self.action = ttk.Button(actions, text="Grabar", style="Message.TButton", command=self.record_or_send)
        self.action.pack(side="left", fill="x", expand=True)
        self.cancel = ttk.Button(actions, text="Descartar", command=self.discard, state="disabled")
        self.cancel.pack(side="left", padx=(10, 0))
        self.status = tk.StringVar(value="Listo para enviar a Lux." if self.microphones else "No hay ningún micrófono disponible.")
        ttk.Label(panel, textvariable=self.status, style="Lux.TLabel", wraplength=410).pack(anchor="w")
        if not self.microphones:
            self.action.configure(state="disabled")

    def record_or_send(self):
        if self.stream is not None:
            self.finish()
        elif self.pending is not None:
            self.send()
        else:
            self.start()

    def start(self):
        mic = self.microphones[self.device.current()]
        self.pcm.clear()
        self.limit = mic.rate * 2 * MAX_SECONDS
        self.rate = mic.rate
        self.started_at = time.monotonic()
        capture = None
        try:
            capture = sd.RawInputStream(device=mic.index, channels=1, samplerate=mic.rate,
                                        dtype="int16", callback=self.collect)
            capture.start()
        except sd.PortAudioError as error:
            if capture:
                capture.close()
            self.status.set(f"No se pudo abrir el micrófono: {error}")
            return
        self.stream = capture
        self.device.configure(state="disabled")
        self.action.configure(text="Parar y enviar")
        self.cancel.configure(state="normal")
        self.tick()

    def collect(self, data, _frames, _timing, _status):
        with self.lock:
            self.pcm.extend(data[: self.limit - len(self.pcm)])

    def tick(self):
        if self.stream is None:
            return
        elapsed = min(MAX_SECONDS, int(time.monotonic() - self.started_at))
        if elapsed == MAX_SECONDS:
            self.finish()
            return
        self.status.set(f"Grabando · {elapsed:02d} s de {MAX_SECONDS} s")
        self.tick_timer = self.root.after(200, self.tick)

    def stop(self):
        if self.tick_timer:
            self.root.after_cancel(self.tick_timer)
            self.tick_timer = None
        capture, self.stream = self.stream, None
        if capture:
            capture.close()

    def finish(self):
        self.stop()
        with self.lock:
            pcm = bytes(self.pcm)
            self.pcm.clear()
        if not pcm:
            self.reset("No se grabó audio.")
            return
        self.pending = encode_wav(pcm, self.rate)
        self.send()

    def send(self):
        self.status.set("Enviando y reproduciendo en Lux…")
        self.action.configure(text="Enviando…", state="disabled")
        self.cancel.configure(state="disabled")
        Thread(target=self.transmit, args=(self.pending,), daemon=True).start()
        self.poll_result()

    def transmit(self, data):
        try:
            send_message(data, self.remote, self.key)
        except (RuntimeError, subprocess.SubprocessError, OSError) as error:
            self.results.put(str(error))
        else:
            self.results.put(None)

    def poll_result(self):
        try:
            error = self.results.get_nowait()
        except Empty:
            self.root.after(100, self.poll_result)
            return
        if error is not None:
            self.status.set(f"No se confirmó la reproducción. {error}")
            self.action.configure(text="Reintentar envío", state="normal")
            self.cancel.configure(state="normal")
        else:
            self.reset("Mensaje reproducido en Lux.")

    def reset(self, message):
        self.pending = None
        self.device.configure(state="readonly")
        self.action.configure(text="Grabar", state="normal")
        self.cancel.configure(state="disabled")
        self.status.set(message)

    def discard(self):
        self.stop()
        self.pcm.clear()
        self.reset("Mensaje descartado.")

    def close(self):
        self.stop()
        self.root.destroy()


def main():
    parser = argparse.ArgumentParser(description="Enviar mensajes de voz a Lux")
    parser.add_argument("--remote", default="destino@lux.local")
    parser.add_argument("--key", type=Path, default=Path.home() / ".ssh/pi5_ed25519")
    options = parser.parse_args()
    root = tk.Tk()
    Messenger(root, options.remote, options.key)
    root.mainloop()


if __name__ == "__main__":
    main()
