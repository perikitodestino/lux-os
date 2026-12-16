import { suspended, whileUpdating } from "../lib/updates";
import { Flight, STEP } from "./flight";
import { onPage } from "../lib/page";
import { makeScene } from "./scene";

onPage("#sky", (visit) => {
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
  const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)");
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

  let animation: number;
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
    if (phase !== "over" && phase !== "paused") {
      render(flight, phase === "ready" && reduceMotion.matches ? 0 : now / 1000);
    }
    animation = requestAnimationFrame(frame);
  }

  function flap() {
    if (suspended() || document.querySelector("dialog[open]")) return;
    const phase = flight.phase;
    flight.flap();
    if (phase !== flight.phase) updateHud();
  }

  function reset() {
    if (suspended()) return;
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
    if (event.altKey || event.ctrlKey || event.metaKey || document.querySelector("dialog[open]")) return;
    if (event.target instanceof Element && event.target.closest("button, a, input, select, textarea")) return;
    if (event.code === "Space" || (event.code === "Enter" && event.target === canvas)) {
      event.preventDefault();
      if (!event.repeat) flap();
    }
    if (event.code === "KeyR" && !event.repeat) reset();
  }, { signal: visit });
  function pause() {
    lastTime = remainder = 0;
    if (flight.phase === "flying") {
      flight.phase = "paused";
      updateHud();
    }
  }
  document.addEventListener("focusin", event => {
    if (event.target instanceof Element && event.target.closest("dialog")) pause();
  }, { signal: visit });

  interface Reading { taps: number; pressed: boolean }
  let lastTaps: number | undefined;
  function onReading(sample: Reading | null) {
    sensor.dataset.pressed = String(sample?.pressed ?? false);
    level.textContent = sample ? (sample.pressed ? "1" : "0") : "sin señal";
    taps.textContent = sample ? sample.taps + (sample.taps === 1 ? " toque" : " toques") : "—";
    // A fresh subscription establishes a baseline. Never replay taps after a disconnect.
    if (sample && lastTaps !== undefined && sample.taps > lastTaps) {
      flap();
      if (!reduceMotion.matches) sensor.animate([{ color: "#fff" }, { color: "#2ddb91" }], 300);
    }
    lastTaps = sample?.taps;
  }

  updateHud();
  render(flight, 0);
  return whileUpdating(signal => {
    animation = requestAnimationFrame(frame);
    const stream = "EventSource" in window ? new EventSource("/api/sensors/touch") : null;
    if (stream) {
      stream.onmessage = event => onReading(JSON.parse(event.data));
      stream.onerror = () => onReading(null);
    }
    signal.addEventListener("abort", () => {
      cancelAnimationFrame(animation);
      pause();
      stream?.close();
      lastTaps = undefined;
    }, { once: true });
  });
});
