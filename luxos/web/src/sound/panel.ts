import { onPage } from "../lib/page";
import { pollUpdates } from "../lib/updates";

onPage("#signal", (visit) => {
  const slider = document.querySelector<HTMLInputElement>("#threshold")!;
  const enabled = document.querySelector<HTMLInputElement>("#enabled")!;
  const reset = document.querySelector<HTMLButtonElement>("#reset-count")!;
  const light = document.querySelector<HTMLButtonElement>("#light-toggle")!;
  const error = document.getElementById("error")!;
  const sensorStatus = document.getElementById("status")!;
  const gesture = document.getElementById("gesture")!;
  const canvas = document.querySelector<HTMLCanvasElement>("#signal")!;
  const ctx = canvas.getContext("2d")!;
  const samples: number[] = [];
  let checkedLocalThreshold = false;
  let lastSample = 0;
  let dragging = false;
  let pending = 0;
  let generation = 0;
  let lastPair: number | null | undefined;
  let flashUntil = 0;

  function show(id: string, value: string) {
    const element = document.getElementById(id)!;
    if (element.textContent !== value) element.textContent = value;
  }

  function draw() {
    const { width, height } = canvas;
    ctx.clearRect(0, 0, width, height);
    ctx.fillStyle = "#303030";
    for (let y = height / 4; y < height; y += height / 4) ctx.fillRect(0, y, width, 1);
    samples.forEach((value, index) => {
      const h = Math.max(2, value / 65535 * height);
      ctx.fillStyle = value >= slider.valueAsNumber ? "#2ddb91" : "#737373";
      ctx.fillRect(width - (samples.length - index) * 9, height - h, 7, h);
    });
    ctx.fillStyle = "#ffd48a";
    ctx.fillRect(0, Math.min(height - 2, height * (1 - slider.valueAsNumber / 65535)), width, 2);
  }

  interface State {
    live: boolean;
    enabled: boolean;
    available: boolean;
    configured: boolean;
    threshold: number;
    hits: number;
    pairs: number;
    waiting: boolean;
    lastPair: number | null;
    busy: boolean;
    message: string;
  }

  function report(state: State) {
    if (!dragging && !pending) {
      slider.value = String(state.threshold);
      show("threshold-value", slider.value);
    }
    slider.disabled = false;
    enabled.disabled = !state.available || pending > 0;
    enabled.checked = state.enabled;
    light.disabled = !state.available || state.busy || pending > 0;
    show("light-result", state.message);
    reset.disabled = false;
    show("hits", String(state.hits));
    show("pairs", String(state.pairs));
    show("mode", !state.available ? "Govee sin configurar" : state.enabled
      ? state.live ? "Control por palmadas activo" : "Control activado · Sin señal del sensor" : "Modo de prueba · luz sin cambios");
    if (lastPair !== undefined && state.lastPair && lastPair !== state.lastPair) {
      flashUntil = performance.now() + 1300;
    }
    lastPair = state.lastPair;
    const pair = state.busy || (state.lastPair && performance.now() < flashUntil);
    gesture.dataset.step = pair ? "2" : state.waiting ? "1" : "0";
    show("feedback", !state.live ? "Esperando el sensor" : state.busy ? "Consultando Govee…"
      : pair ? "¡Doble palmada!" : state.waiting ? "Falta una palmada" : "Esperando palmadas");
    show("result", state.lastPair ? new Date(state.lastPair).toLocaleTimeString("es") + " · " + state.message : "");
  }

  async function change(command: Record<string, number | boolean>) {
    pending++;
    generation++;
    enabled.disabled = true;
    light.disabled = true;
    try {
      const response = await fetch("/api/sensors/claps", {
        method: "PATCH", headers: { "Content-Type": "application/json" },
        body: JSON.stringify(command), signal: AbortSignal.timeout(3000),
      });
      if (!response.ok) throw new Error();
      error.textContent = "";
    } catch {
      error.textContent = "La Pi no ha confirmado el ajuste.";
    } finally {
      pending--;
    }
  }

  slider.addEventListener("pointerdown", () => { dragging = true; });
  slider.addEventListener("input", () => {
    show("threshold-value", slider.value);
    draw();
  });
  slider.addEventListener("change", () => { void change({ threshold: slider.valueAsNumber }); });
  window.addEventListener("pointerup", () => { dragging = false; }, { signal: visit });
  window.addEventListener("pointercancel", () => { dragging = false; }, { signal: visit });
  enabled.addEventListener("change", () => { void change({ enabled: enabled.checked }); });
  reset.addEventListener("click", () => { void change({ reset: true }); });
  light.addEventListener("click", () => { void change({ toggle: true }); });

  async function readState(signal: AbortSignal) {
    const version = generation;
    try {
      if (pending) return;
      const response = await fetch("/api/sensors/claps", { signal: AbortSignal.any([signal, AbortSignal.timeout(2000)]) });
      if (!response.ok) throw new Error();
      const state: State = await response.json();
      if (signal.aborted || version !== generation) return;
      if (!state.configured && !checkedLocalThreshold) {
        checkedLocalThreshold = true;
        let initial = 0;
        try {
          const saved = Number(localStorage.getItem("lux.sound.threshold"));
          if (saved >= 500 && saved <= 65500 && saved % 100 === 0) initial = saved;
        } catch { /* Use the default on first connection. */ }
        if (initial) {
          await change({ initial });
          return;
        }
      }
      report(state);
    } catch {
      if (signal.aborted) return;
      show("mode", "Detector sin conexión");
      show("feedback", "Sin datos del detector");
      slider.disabled = enabled.disabled = reset.disabled = light.disabled = true;
    }
  }

  async function refresh(signal: AbortSignal) {
    try {
      const response = await fetch("/api/sensors/sound", { signal: AbortSignal.any([signal, AbortSignal.timeout(1500)]) });
      if (!response.ok) throw new Error();
      const reading = await response.json();
      if (signal.aborted) return;
      show("status", reading ? "En directo · 50 ms" : "Sin lecturas");
      sensorStatus.dataset.live = String(Boolean(reading));
      if (reading && reading.timestamp !== lastSample) {
        lastSample = reading.timestamp;
        const amplitude = reading.high - reading.low;
        samples.push(amplitude);
        if (samples.length > 100) samples.shift();
        draw();
        show("range", `Pico a pico ${amplitude} · ADC ${reading.low}–${reading.high}`);
        show("digital", `Nivel ${reading.level} · ${reading.edges} cambios`);
      } else if (!reading) {
        samples.length = 0;
        draw();
        show("range", "—");
        show("digital", "—");
      }
    } catch {
      if (signal.aborted) return;
      samples.length = 0;
      draw();
      show("range", "—");
      show("digital", "—");
      show("status", "Sin conexión");
      sensorStatus.dataset.live = "false";
    }
  }
  const stopState = pollUpdates(readState, () => sensorStatus.dataset.live === "true" ? 160 : 800);
  const stopSamples = pollUpdates(refresh, () => sensorStatus.dataset.live === "true" ? 40 : 600);
  return () => {
    stopState();
    stopSamples();
  };
});
