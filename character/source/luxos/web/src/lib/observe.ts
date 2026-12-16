import { useSyncExternalStore } from "react";
import type { HardwareStatus } from "./status";
import { sampleInterval, type Overview } from "./system";

// One request per resource and visible tab, even with multiple Astro islands.
export function resource<T>(url: string, interval: number) {
  const listeners = new Set<() => void>();
  let snapshot: T | null | undefined;
  let timer: ReturnType<typeof setTimeout>;
  let active: AbortController | undefined;

  function stop() {
    clearTimeout(timer);
    active?.abort();
    active = undefined;
  }

  async function poll() {
    stop();
    if (document.hidden || !listeners.size) return;
    const controller = active = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 5000);
    let next: T | null = null;
    try {
      const result = await fetch(url, { signal: controller.signal, cache: "no-store" });
      if (result.ok) next = await result.json();
    } catch {
      // A stale successful response must not keep the robot marked online.
    } finally {
      clearTimeout(timeout);
    }
    if (active !== controller) return;
    snapshot = next;
    listeners.forEach(update => update());
    timer = setTimeout(poll, interval);
  }

  function subscribe(callback: () => void) {
    listeners.add(callback);
    if (listeners.size === 1) {
      document.addEventListener("visibilitychange", poll);
      void poll();
    }
    return () => {
      listeners.delete(callback);
      if (!listeners.size) {
        stop();
        snapshot = undefined;
        document.removeEventListener("visibilitychange", poll);
      }
    };
  }
  const inactive = () => () => {};
  return function useResource(initial?: T, enabled = true) {
    return useSyncExternalStore(enabled ? subscribe : inactive, () => snapshot === undefined ? initial : snapshot, () => initial);
  };
}

// Only the front page plots the history. Other routes need a smaller heartbeat.
const summary = typeof window !== "undefined" && location.pathname !== "/";
export const useOverview = resource<Overview>(summary ? "/api/overview?summary" : "/api/overview", summary ? 5000 : sampleInterval);
export const useHardware = resource<HardwareStatus>("/api/status", 3000);
export const useAudio = resource<HardwareStatus>("/api/status?audio", 3000);
