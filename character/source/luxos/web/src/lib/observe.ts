import { pollUpdates, subscribeUpdates, suspended } from "./updates";
import { useSyncExternalStore } from "react";
import type { HardwareStatus } from "./status";
import { sampleInterval, type Overview } from "./system";

// One request per resource and visible tab, even with multiple Astro islands.
export function resource<T>(url: string, interval: number) {
  const listeners = new Set<() => void>();
  let snapshot: T | null | undefined;
  let stop: () => void;

  async function poll(signal: AbortSignal) {
    let next: T | null = null;
    try {
      const result = await fetch(url, { signal: AbortSignal.any([signal, AbortSignal.timeout(5000)]), cache: "no-store" });
      if (result.ok) next = await result.json();
    } catch {
      // A stale successful response must not keep the robot marked online.
    }
    if (signal.aborted) return;
    snapshot = next;
    listeners.forEach(update => update());
  }

  function subscribe(callback: () => void) {
    listeners.add(callback);
    if (listeners.size === 1) {
      stop = pollUpdates(poll, interval);
    }
    return () => {
      listeners.delete(callback);
      if (!listeners.size) {
        stop();
        snapshot = undefined;
      }
    };
  }
  const inactive = () => () => {};
  return function useResource(initial?: T, enabled = true) {
    return useSyncExternalStore(enabled ? subscribe : inactive, () => snapshot === undefined ? initial : snapshot, () => initial);
  };
}

// The same tab can visit both routes without reloading this module.
const useHistory = resource<Overview>("/api/overview", sampleInterval);
const useSummary = resource<Overview>("/api/overview?summary", 5000);

export function useOverview(initial: Overview, history = false) {
  const full = useHistory(initial, history);
  const summary = useSummary(initial, !history);
  return history ? full : summary;
}

export const useHardware = resource<HardwareStatus>("/api/status", 3000);
export const useAudio = resource<HardwareStatus>("/api/status?audio", 3000);

export function useSuspended() {
  return useSyncExternalStore(subscribeUpdates, suspended, () => true);
}
