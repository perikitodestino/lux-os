import { execFile } from "node:child_process";
import { readFile, statfs } from "node:fs/promises";
import { cpus, freemem, totalmem, uptime } from "node:os";
import { promisify } from "node:util";

import {
  historySize, measure, sampleInterval, services, traffic,
  type Counters, type Measurement, type Overview, type Service, type ServiceStates,
} from "../lib/system";

const exec = promisify(execFile);
const linux = process.platform === "linux";
const read = (path: string) => linux ? readFile(path, "utf8").catch(() => "") : Promise.resolve("");

async function probeUnits(): Promise<ServiceStates> {
  const states: ServiceStates = {
    "lux-os": "unknown", "lux-web": "unknown", "lux-voice": "unknown", "lux-drive": "unknown",
  };
  if (!linux) return states;
  const { stdout } = await exec("systemctl", [
    "--user", "show", ...Object.keys(services).map(name => name + ".service"),
    "--property=Id,LoadState,ActiveState",
  ], { timeout: 1700 }).catch(() => ({ stdout: "" }));
  for (const block of stdout.split(/\n\n/)) {
    const unit = block.match(/^Id=(.+)\.service$/m)?.[1];
    if (!unit || !Object.hasOwn(services, unit) || !/^LoadState=loaded$/m.test(block)) continue;
    const state = block.match(/^ActiveState=(.+)$/m)?.[1];
    if (state === "active" || state === "inactive" || state === "failed") states[unit as Service] = state;
  }
  return states;
}

let unitCache: { until: number; value: Promise<ServiceStates> } | undefined;

export function getUnits() {
  if (!unitCache || Date.now() >= unitCache.until) {
    unitCache = { until: Date.now() + 3000, value: probeUnits() };
  }
  return unitCache.value;
}

const machine = read("/proc/device-tree/model").then(raw => raw.match(/Raspberry Pi \d+\w?/)?.[0] ?? "Equipo local");

async function getDisk() {
  try {
    const { blocks, bsize, bfree } = await statfs(process.cwd());
    return blocks ? { total: blocks * bsize, used: (blocks - bfree) * bsize } : null;
  } catch {
    return null;
  }
}

let previous: Counters | undefined;
const history: Measurement[] = [];

async function collect() {
  const [device, memory, network, thermal, disk] = await Promise.all([
    machine, read("/proc/meminfo"), read("/proc/net/dev"),
    read("/sys/class/thermal/thermal_zone0/temp"), getDisk(),
  ]);
  const processors = cpus();
  const ticks = processors.reduce((sum, { times: t }) => ({
    total: sum.total + t.idle + t.user + t.nice + t.sys + t.irq,
    idle: sum.idle + t.idle,
  }), { total: 0, idle: 0 });
  const current = { ...ticks, ...traffic(network), time: Date.now() };
  history.push(measure(previous, current));
  if (history.length > historySize) history.shift();
  previous = current;
  const total = totalmem();
  const available = Number(memory.match(/^MemAvailable:\s*(\d+)/m)?.[1]) * 1024 || freemem();
  const frequency = processors[0]?.speed;
  return {
    device, uptime: Math.floor(uptime()), cores: processors.length,
    temperature: device.startsWith("Raspberry Pi") && thermal.trim() && Number.isFinite(+thermal) ? +thermal / 1000 : null,
    frequency: frequency > 0 ? frequency : null, disk,
    memory: total > 0 ? { total, used: Math.max(0, total - available) } : null,
    history: history.slice(),
  };
}

// A single, bounded ring per Node process. Never persist telemetry to the microSD.
let latest: Awaited<ReturnType<typeof collect>> | undefined;
let sampling: Promise<void> | undefined;
let timer: ReturnType<typeof setInterval> | undefined;
function tick() {
  return sampling ??= collect().then(result => { latest = result; }).finally(() => { sampling = undefined; });
}

export async function getOverview(): Promise<Overview> {
  if (!timer) {
    timer = setInterval(() => { void tick().catch(() => {}); }, sampleInterval);
    timer.unref();
  }
  if (!latest || Date.now() - latest.history[latest.history.length - 1].at > sampleInterval * 2) await tick();
  return { ...latest!, units: await getUnits() };
}

if (import.meta.hot) import.meta.hot.dispose(() => clearInterval(timer));
