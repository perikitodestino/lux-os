// The manual preference belongs to this tab. Visibility only suspends it.
const key = "lux.updates.paused";
const listeners = new Set<() => void>();
let manual = false;
let away = false;

function restore() {
  try { manual = sessionStorage.getItem(key) === "1"; } catch { /* In-memory fallback. */ }
}

function notify() {
  listeners.forEach(listener => listener());
}

if (typeof window !== "undefined") {
  restore();
  document.addEventListener("visibilitychange", notify);
  window.addEventListener("pagehide", () => { away = true; notify(); });
  window.addEventListener("pageshow", () => { away = false; restore(); notify(); });
}

export const manuallyPaused = () => manual;
export const suspended = () => manual || away || document.hidden;

export function toggleUpdates() {
  manual = !manual;
  try { sessionStorage.setItem(key, manual ? "1" : "0"); } catch { /* Optional storage. */ }
  notify();
}

export function subscribeUpdates(listener: () => void) {
  listeners.add(listener);
  return () => { listeners.delete(listener); };
}

// One lifetime per visible, unpaused interval. No duplicate starts on pageshow.
export function whileUpdating(start: (signal: AbortSignal) => void) {
  let active: AbortController | undefined;
  function change() {
    if (suspended()) {
      active?.abort();
      active = undefined;
    } else if (!active) {
      active = new AbortController();
      start(active.signal);
    }
  }
  const unsubscribe = subscribeUpdates(change);
  change();
  return () => { unsubscribe(); active?.abort(); };
}

export function pollUpdates(read: (signal: AbortSignal) => Promise<void>, delay: number | (() => number)) {
  return whileUpdating(signal => {
    let timer: ReturnType<typeof setTimeout>;
    signal.addEventListener("abort", () => clearTimeout(timer), { once: true });
    async function tick() {
      await read(signal);
      if (!signal.aborted) timer = setTimeout(tick, typeof delay === "number" ? delay : delay());
    }
    void tick();
  });
}
