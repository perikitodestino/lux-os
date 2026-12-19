import asyncio
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
import hashlib
import json
import logging
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event

from websockets.asyncio.client import connect
from websockets.exceptions import ConnectionClosed

from modules.paths import PROFILE, SECRETS as CONFIG
from modules.playback.audio import synthesize, notice_voice, notice_path
from .input import run_input


LOG = logging.getLogger("lux.live")
MODEL = "gpt-live-1.1"
LIVE_URL = "wss://api.openai.com/v1/live/sessions"
RATE = 24_000
FRAME = RATE * 2 // 25
VOICE = "marin"
IDENTITY = Path(__file__).with_name("live_identity.txt")


def session_config(settings, *, instructions=None):
    if instructions is None:
        instructions = IDENTITY.read_text(encoding="utf-8").strip()
        try:
            profile = PROFILE.read_text(encoding="utf-8").strip()
        except FileNotFoundError:
            profile = ""
        if profile:
            instructions += "\n\nPerfil de tu compañero\n" + profile
    return {
        "model": MODEL,
        "instructions": instructions,
        "audio": {"format": {"type": "audio/pcm", "rate": RATE}, "output": {"voice": settings.get("live_voice", VOICE)}},
        "store": False,
        "delegation": {"type": "client"},
    }


def connection(key):
    identifier = hashlib.sha256(f"lux:{Path.home().name}".encode()).hexdigest()
    return connect(LIVE_URL, additional_headers={
        "Authorization": "Bearer " + key,
        "OpenAI-Safety-Identifier": identifier,
    }, open_timeout=10, close_timeout=2, max_queue=8)


async def receive(socket):
    event = json.loads(await socket.recv())
    if event["type"] == "error":
        error = event.get("error") or {}
        raise RuntimeError(f"GPT-Live devolvió un error ({error.get('code', 'sin código')})")
    return event


async def wait_for_event(socket, event_type):
    while True:
        event = await receive(socket)
        if event["type"] == event_type:
            return event


async def start_session(socket, config):
    await socket.send(json.dumps({"type": "session.start", "session": config}))
    return await asyncio.wait_for(wait_for_event(socket, "session.started"), timeout=12)


async def close_session(socket):
    try:
        async with asyncio.timeout(4):
            await socket.send('{"type":"session.close"}')
            event = await wait_for_event(socket, "session.closed")
            LOG.info("Sesión GPT-Live cerrada")
            return event
    except (TimeoutError, ConnectionClosed, RuntimeError) as error:
        LOG.info("Cierre GPT-Live sin confirmación: %s", type(error).__name__)
        return None


@asynccontextmanager
async def audio_process(*command, **kwargs):
    process = await asyncio.create_subprocess_exec(*command, **kwargs)
    try:
        yield process
    finally:
        if process.returncode is None:
            try:
                process.kill()
            except ProcessLookupError:
                pass
        await process.communicate()


async def play_notice(path, volume):
    async with audio_process("pw-play", f"--volume={volume}", str(path)) as player:
        if await asyncio.wait_for(player.wait(), 10) != 0:
            raise RuntimeError("Falló el aviso de voz de GPT-Live")


async def send_microphone(socket, microphone):
    while True:
        audio = await microphone.readexactly(FRAME)
        await socket.send(json.dumps({"type": "session.input_audio.append", "audio": base64.b64encode(audio).decode("ascii")}))


async def play_output(socket, output):
    while True:
        event = await receive(socket)
        if event["type"] == "session.closed":
            return
        if event["type"] == "session.output_audio.delta":
            output.write(base64.b64decode(event["delta"]))
            await output.drain()


async def stream_audio(socket, volume, listening):
    pcm = ("--raw", "--rate", str(RATE), "--channels", "1", "--format", "s16", "--latency", "40ms")
    async with (
        audio_process("pw-cat", "--record", *pcm, "-", stdout=asyncio.subprocess.PIPE) as microphone,
        audio_process("pw-cat", "--playback", *pcm, "--media-role", "Communication", f"--volume={volume}", "-", stdin=asyncio.subprocess.PIPE) as player,
    ):
        player.stdin.transport.set_write_buffer_limits(high=FRAME * 3, low=FRAME)
        sender = asyncio.create_task(send_microphone(socket, microphone.stdout))
        reader = asyncio.create_task(play_output(socket, player.stdin))
        exits = [asyncio.create_task(proc.wait()) for proc in (player, microphone)]
        listening.set()
        try:
            done, _ = await asyncio.wait((sender, reader, *exits), return_when=asyncio.FIRST_COMPLETED)
            if any(task in done for task in exits):
                raise RuntimeError("Dispositivo de audio desconectado")
            for task in done:
                task.result()
            return reader in done
        finally:
            listening.clear()
            sender.cancel()
            reader.cancel()
            for task in exits:
                task.cancel()
            await asyncio.gather(sender, reader, *exits, return_exceptions=True)


async def conversation(settings, activation, notice_volume, live_volume, listening, activated):
    key = (CONFIG / "openai.key").read_text(encoding="utf-8").strip()
    async with connection(key) as socket:
        await start_session(socket, session_config(settings))
        LOG.info("Sesión GPT-Live lista")
        closed = False
        try:
            await play_notice(activation, notice_volume)
            activated.set()
            closed = await stream_audio(socket, live_volume, listening)
        finally:
            if not closed:
                await close_session(socket)


async def until_stopped(work, *stops):
    task = asyncio.create_task(work)
    try:
        while not any(stop.is_set() for stop in stops):
            done, _ = await asyncio.wait((task,), timeout=0.05)
            if done:
                return task.result()
    finally:
        if not task.done():
            task.cancel()
        await asyncio.gather(task, return_exceptions=True)


async def button_session(settings, notices, playback, cancel, stop, listening):
    notice_volume = playback.get("volume", 0.60)
    live_volume = playback.get("live_volume", notice_volume)
    activated = Event()
    try:
        await until_stopped(conversation(settings, notices[0], notice_volume, live_volume, listening, activated), cancel, stop)
    finally:
        if activated.is_set() and not stop.is_set():
            await until_stopped(play_notice(notices[1], notice_volume), stop)


class LiveButton:
    def __init__(self, submit):
        self.submit = submit
        self.previous = None
        self.session = None
        self.cancel = Event()
        self.listening = Event()
        self.error = None

    def state(self):
        if self.session is None:
            return "idle"
        if self.cancel.is_set():
            return "closing"
        return "listening" if self.listening.is_set() else "starting"

    def disconnect(self):
        self.previous = None
        self.cancel.set()

    def completed(self):
        if self.session is not None and self.session.done():
            finished, self.session = self.session, None
            try:
                finished.result()
            except Exception:
                self.error = "No se pudo completar la sesión de GPT-Live."
                LOG.exception("Falló la sesión GPT-Live")

    def event(self, _sequence, pressed):
        previous, self.previous = self.previous, pressed
        if previous is False and pressed:
            self.completed()
            if self.session is None:
                self.error = None
                self.cancel = Event()
                self.session = self.submit(self.cancel)
            else:
                self.cancel.set()
        return False


def run(settings, config, stop):
    playback = config.get("playback", {})
    with TemporaryDirectory(prefix="lux-live-") as temp, ThreadPoolExecutor(max_workers=1) as pool:
        notices = [Path(temp) / "on.wav", Path(temp) / "off.wav"]

        def prepare_notices(key):
            if key != "auto":
                return [notice_path(key, phrase) for phrase in ("Activado", "Desactivado")]
            for phrase, target in zip(("Activado", "Desactivado"), notices):
                synthesize(phrase, target, voice=playback.get("notice_voice", "es_ES-sharvard-medium"))

            return notices

        key = notice_voice()
        ready = pool.submit(prepare_notices, key)

        def listen(cancel):
            nonlocal ready, key
            selected = notice_voice()
            if ready is None or selected != key:
                key = selected
                ready = None
                clips = prepare_notices(key)
            else:
                try:
                    clips = ready.result()
                except Exception:
                    ready = None
                    raise
            asyncio.run(button_session(settings, clips, playback, cancel, stop, controller.listening))

        controller = LiveButton(lambda cancel: pool.submit(listen, cancel))
        run_input("live", controller, config.get("movement", {}).get("port"), stop)
