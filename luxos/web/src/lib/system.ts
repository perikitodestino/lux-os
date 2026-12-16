export const sampleInterval = 2_000;
export const historySize = 60;

export interface Counters {
  total: number;
  idle: number;
  received: number | null;
  sent: number | null;
  time: number;
}

export interface Measurement {
  at: number;
  cpu: number | null;
  incoming: number | null;
  outgoing: number | null;
}

export type UnitState = "active" | "inactive" | "failed" | "unknown";

export const services = {
  "lux-os": "Núcleo de Lux",
  "lux-web": "Panel web",
  "lux-voice": "Conversación",
  "lux-drive": "Telemetría de movimiento",
} as const;
export type Service = keyof typeof services;
export type ServiceStates = Record<Service, UnitState>;
export interface Capacity { used: number; total: number }

export interface Overview {
  device: string;
  uptime: number;
  temperature: number | null;
  frequency: number | null;
  cores: number;
  memory: Capacity | null;
  disk: Capacity | null;
  history: Measurement[];
  units: ServiceStates;
}

export function measure(before: Counters | undefined, now: Counters): Measurement {
  const empty = { at: now.time, cpu: null, incoming: null, outgoing: null };
  if (!before) return empty;
  const seconds = (now.time - before.time) / 1000;
  if (seconds <= 0 || seconds > 2.5 * sampleInterval / 1000) return empty;
  const ticks = now.total - before.total;
  const idle = now.idle - before.idle;
  function rate(a: number | null, b: number | null) {
    return a !== null && b !== null && b >= a ? Math.round((b - a) / seconds) : null;
  }
  return {
    at: now.time,
    cpu: ticks <= 0 || idle < 0 || idle > ticks ? null : Math.round(1000 * (ticks - idle) / ticks) / 10,
    incoming: rate(before.received, now.received),
    outgoing: rate(before.sent, now.sent),
  };
}

export function traffic(data: string) {
  let received = 0;
  let sent = 0;
  let found = false;
  for (const line of data.split("\n")) {
    const [device, fields] = line.split(":");
    if (!fields || device.trim() === "lo") continue;
    const values = fields.trim().split(/\s+/).map(Number);
    if (!Number.isFinite(values[0]) || !Number.isFinite(values[8])) continue;
    received += values[0];
    sent += values[8];
    found = true;
  }
  return found ? { received, sent } : { received: null, sent: null };
}

export function number(value: number, precision = 0) {
  return value.toLocaleString("es-ES", { minimumFractionDigits: precision, maximumFractionDigits: precision });
}

export function size(bytes: number, rate = false) {
  const units = ["B", "kB", "MB", "GB", "TB"];
  const index = Math.min(units.length - 1, Math.floor(Math.log10(Math.max(1, bytes)) / 3));
  return number(bytes / 1000 ** index, index ? 1 : 0) + " " + units[index] + (rate ? "/s" : "");
}

export function duration(seconds: number) {
  const minutes = Math.floor(seconds / 60);
  const hours = Math.floor(minutes / 60);
  return hours >= 24 ? Math.floor(hours / 24) + " d " + hours % 24 + " h"
    : hours ? hours + " h " + minutes % 60 + " min" : minutes + " min";
}

export function clock(at: number) {
  return new Date(at).toLocaleTimeString("es-ES", { hour12: false, timeZone: "Europe/Madrid" });
}

export function usage(capacity: Capacity) {
  return Math.round(100 * capacity.used / capacity.total);
}
