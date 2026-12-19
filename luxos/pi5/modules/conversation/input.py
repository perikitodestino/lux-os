import json
import logging
import os
from pathlib import Path
import socketserver
from threading import Lock, Thread
import time

LOG = logging.getLogger("lux.conversation.input")
WEB_LEASE = 8
PICO = "pico"


class VoiceInput:
    """Serialize access to one voice controller for USB and browser input."""

    def __init__(self, mode, controller):
        self.generation = os.urandom(16).hex()
        self.mode = mode
        self.controller = controller
        self.lock = Lock()
        self.owner = None
        self.pico_pressed = None
        self.deadline = 0
        self.wake = None

    def _state(self):
        self.controller.completed()
        state = self.controller.state()
        if self.owner not in (None, PICO) and time.monotonic() >= self.deadline:
            if state in ("starting", "recording", "listening"):
                LOG.info("Control web desconectado. Cerrando la entrada de voz.")
                try:
                    self.controller.disconnect()
                except RuntimeError as error:
                    LOG.warning("Al cerrar la captura: %s", error)
                state = self.controller.state()
        if state == "idle" and self.wake and self.wake.phase in ("prompt", "listening"):
            return "processing"
        if state == "idle":
            self.owner = None
        return state

    def completed(self):
        with self.lock:
            self._state()

    def disconnect(self):
        with self.lock:
            self.pico_pressed = None
            if self.owner == PICO:
                self.controller.disconnect()

    def event(self, sequence, pressed):
        with self.lock:
            previous, self.pico_pressed = self.pico_pressed, pressed
            state = self._state()
            if self.owner == PICO:
                return self.controller.event(sequence, pressed)
            if state == "idle" and previous is False and pressed:
                if self.wake:
                    self.wake.release()
                self.controller.event(sequence, False)
                ready = self.controller.event(sequence, True)
                self.owner = PICO
                return ready
            return False

    def web(self, action, client, expected=None):
        with self.lock:
            state = self._state()
            if expected is not None and expected != [self.mode, self.generation]:
                return self._status(state, client, "Ha cambiado la sesión. Vuelve a pulsar.")
            if action == "start" and self.owner != client:
                if state != "idle":
                    return self._status(state, client, "Lux está ocupado.")
                if self.wake:
                    self.wake.release()
                self.controller.event(0, False)
                self.controller.event(0, True)
                self.owner = client
                self.deadline = time.monotonic() + WEB_LEASE
            if client and self.owner == client:
                if action == "keep":
                    self.deadline = time.monotonic() + WEB_LEASE
                elif action == "finish" and state in ("starting", "recording", "listening"):
                    if self.mode == "classic":
                        self.controller.event(0, False)
                    else:
                        self.controller.disconnect()
                elif action == "cancel" and state in ("starting", "recording", "listening"):
                    self.controller.disconnect()
            return self._status(self._state(), client)

    def _status(self, state, client, error=None):
        return {
            **({"wakeState": self.wake.phase, "detections": self.wake.count, "silent": self.wake.silent,
                "wakeStats": self.wake.stats.copy() if self.wake.silent else None} if self.wake else {}),
            "mode": self.mode, "generation": self.generation,
            "state": state,
            "owned": bool(client and self.owner == client),
            "error": error or self.controller.error,
        }


def run_input(mode, controller, port, stop):
    voice = VoiceInput(mode, controller)
    directory = Path(os.environ["XDG_RUNTIME_DIR"]) / "lux-voice"
    directory.mkdir(mode=0o700, exist_ok=True)
    path = directory / "control.sock"

    class Request(socketserver.StreamRequestHandler):
        def handle(self):
            self.request.settimeout(1)
            try:
                action, client, *args = json.loads(self.rfile.readline(512))
                expected = None if action == "status" else args
                result = voice.web(action, client, expected)
            except (OSError, ValueError, RuntimeError):
                LOG.exception("Falló una orden de voz web")
                result = {"mode": mode, "state": "error", "owned": False, "error": "No se pudo usar el audio de Lux."}
            try:
                self.wfile.write(json.dumps(result).encode() + b"\n")
            except OSError:
                pass

    with socketserver.UnixStreamServer(str(path), Request) as server:
        path.chmod(0o600)
        server.timeout = 0.1
        if mode == "classic":
            from .wake import Wake
            voice.wake = Wake(voice, stop)
            voice.wake.start()
        button = None
        if port and os.environ.get("LUX_PICO_RC") != "1":
            from .button import run_button

            button = Thread(target=run_button, args=(port, stop, voice), name="lux-pico-button", daemon=True)
            button.start()
        try:
            while not stop.is_set():
                server.handle_request()
                voice.completed()
        finally:
            stop.set()
            if voice.wake:
                voice.wake.join(timeout=5)
            if button:
                button.join()
            try:
                controller.disconnect()
            finally:
                path.unlink(missing_ok=True)
