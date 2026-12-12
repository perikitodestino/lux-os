import { Flight, STEP } from "./flight";
import { makeScene } from "./scene";

const canvas = document.querySelector<HTMLCanvasElement>("#sky")!;
const render = makeScene(canvas);
const score = document.getElementById("score")!;
const record = document.getElementById("record")!;
const prompt = document.getElementById("prompt")!;
const over = document.getElementById("result")!;
const restart = document.querySelector<HTMLButtonElement>("#restart")!;
const sensor = document.getElementById("sensor")!;
const level = document.getElementById("level")!;
const taps = document.getElementById("taps")!;
const storageKey = "lux.chispa.best";

let flight = new Flight();
let best = 0;
try {
  best = Number(localStorage.getItem(storageKey)) || 0;
} catch { /* The game also works in storage-restricted browsers. */ }
let previousBest = best;
let lastTime = 0;
let remainder = 0;

function updateHud() {
  const phase = flight.phase;
  canvas.dataset.phase = phase;
  score.textContent = String(flight.score);
  if (flight.score > best) {
    best = flight.score;
    try { localStorage.setItem(storageKey, String(best)); } catch { /* Session only */ }
  }
  record.textContent = String(best);
  prompt.hidden = phase !== "ready" && phase !== "paused";
  prompt.textContent = phase === "paused" ? "Toca para seguir" : "Toca para volar";
  over.hidden = phase !== "over";
  if (!over.hidden) {
    document.getElementById("outcome")!.textContent = best > previousBest ? "¡Nuevo récord!" : "Fin del vuelo";
    document.getElementById("points")!.textContent = flight.score + (flight.score === 1 ? " punto" : " puntos");
  }
}

function frame(now: number) {
  remainder += lastTime ? Math.min((now - lastTime) / 1000, .1) : 0;
  lastTime = now;
  const phase = flight.phase;
  const points = flight.score;
  while (remainder >= STEP) {
    flight.step();
    remainder -= STEP;
  }
  if (phase !== flight.phase || points !== flight.score) updateHud();
  if (phase !== "over" && phase !== "paused") render(flight, now / 1000);
  requestAnimationFrame(frame);
}

function flap() {
  if (document.hidden) return;
  const phase = flight.phase;
  flight.flap();
  if (phase !== flight.phase) updateHud();
}

function reset() {
  previousBest = best;
  flight = new Flight();
  lastTime = remainder = 0;
  updateHud();
  restart.blur();
}

restart.addEventListener("click", reset);
canvas.addEventListener("pointerdown", (event) => {
  if (event.button !== 0 || !event.isPrimary) return;
  event.preventDefault();
  flap();
});
window.addEventListener("keydown", (event) => {
  if (event.altKey || event.ctrlKey || event.metaKey || event.target === restart) return;
  if (event.code === "Space") {
    event.preventDefault();
    if (!event.repeat) flap();
  }
  if (event.code === "KeyR" && !event.repeat) reset();
});
document.addEventListener("visibilitychange", () => {
  lastTime = remainder = 0;
  if (document.hidden && flight.phase === "flying") {
    flight.phase = "paused";
    updateHud();
  }
});

interface Reading { taps: number; pressed: boolean }
let lastTaps: number | undefined;
function onReading(sample: Reading | null) {
  sensor.dataset.pressed = String(sample?.pressed ?? false);
  level.textContent = sample ? (sample.pressed ? "1" : "0") : "sin señal";
  taps.textContent = sample ? sample.taps + (sample.taps === 1 ? " toque" : " toques") : "—";
  // A fresh subscription establishes a baseline. Never replay taps after a disconnect.
  if (sample && lastTaps !== undefined && sample.taps > lastTaps) {
    flap();
    sensor.animate([{ color: "#fff" }, { color: "#73ebce" }], 300);
  }
  lastTaps = sample?.taps;
}

let stream: EventSource | undefined;
function connect() {
  if (stream || !("EventSource" in window)) return;
  stream = new EventSource("/api/sensors/touch");
  stream.onmessage = event => onReading(JSON.parse(event.data));
  stream.onerror = () => onReading(null);
}
window.addEventListener("pagehide", () => {
  stream?.close();
  stream = undefined;
  onReading(null);
});
window.addEventListener("pageshow", connect);
connect();
updateHud();
requestAnimationFrame(frame);
