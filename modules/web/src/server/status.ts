import { execFile } from "node:child_process";
import { readFile, readdir } from "node:fs/promises";
import { promisify } from "node:util";

import { unknownStatus, type AudioPort, type HardwareStatus, type Jack, type Presence } from "../lib/status";

const exec = promisify(execFile);
const commandOptions = {
  timeout: 1800,
  maxBuffer: 2 * 1024 * 1024,
  env: { ...process.env, LC_ALL: "C" },
};

async function probeCamera(): Promise<Presence> {
  try {
    const { stdout, stderr } = await exec("rpicam-hello", ["--list-cameras"], commandOptions);
    const list = stdout + stderr;
    if (/^\s*\d+\s*:\s*\S+/m.test(list)) return "available";
    if (/no cameras? available/i.test(list)) return "missing";
  } catch (error) {
    const result = error as { stdout?: string; stderr?: string };
    if (/no cameras? available/i.test((result.stdout ?? "") + (result.stderr ?? ""))) return "missing";
  }
  return "unknown";
}

interface Route {
  device?: number;
  devices?: number[];
  direction?: string;
  available?: string;
}

interface AudioObject {
  id: number;
  info?: {
    props?: Record<string, string | number>;
    params?: { Route?: Route[]; EnumRoute?: Route[] };
  };
}

function jackState(routes: Route[], profile: number, direction: string): Jack {
  const matching = routes.filter((route) =>
    route.direction === direction && (route.device === profile || route.devices?.includes(profile)),
  );
  if (matching.some((route) => route.available === "yes")) return "plugged";
  if (matching.length && matching.every((route) => route.available === "no")) return "unplugged";
  return "unknown";
}

async function probeAudio(): Promise<Pick<HardwareStatus, "microphone" | "speaker">> {
  const cardId = process.env.LUX_AUDIO_CARD ?? "Device";
  try {
    const [cards, pcm] = await Promise.all([
      readFile("/proc/asound/cards", "utf8"),
      readFile("/proc/asound/pcm", "utf8"),
    ]);
    const card = [...cards.matchAll(/^\s*(\d+)\s+\[([^\]]+)\]/gm)]
      .find((match) => match[2].trim() === cardId)?.[1];
    if (card === undefined) {
      return { microphone: { state: "missing", jack: "unknown" }, speaker: { state: "missing", jack: "unknown" } };
    }

    const devices = pcm.split("\n").filter((line) => Number(line.match(/^(\d+)-/)?.[1]) === Number(card));
    const ports = {
      microphone: { state: devices.some((line) => /\bcapture [1-9]/.test(line)) ? "available" : "missing", jack: "unknown" },
      speaker: { state: devices.some((line) => /\bplayback [1-9]/.test(line)) ? "available" : "missing", jack: "unknown" },
    } satisfies Record<string, AudioPort>;
    try {
      const { stdout } = await exec("pw-dump", [], commandOptions);
      const objects = JSON.parse(stdout) as AudioObject[];
      const adapter = objects.find(({ info }) => String(info?.props?.["api.alsa.card"]) === card);
      const params = adapter?.info?.params;
      const getJack = (mediaClass: string, direction: string) => {
        const node = objects.find(({ info }) =>
          adapter && info?.props?.["media.class"] === mediaClass &&
          String(info?.props?.["device.id"]) === String(adapter.id),
        );
        const profile = Number(node?.info?.props?.["card.profile.device"]);
        if (!Number.isFinite(profile)) return "unknown";
        const current = jackState(params?.Route ?? [], profile, direction);
        return current === "unknown" ? jackState(params?.EnumRoute ?? [], profile, direction) : current;
      };
      return {
        microphone: { ...ports.microphone, jack: getJack("Audio/Source", "Input") },
        speaker: { ...ports.speaker, jack: getJack("Audio/Sink", "Output") },
      };
    } catch {
      // ALSA still reports the hardware endpoints without PipeWire jack information.
      return ports;
    }
  } catch {
    return { microphone: unknownStatus.microphone, speaker: unknownStatus.speaker };
  }
}

async function probePico(): Promise<Presence> {
  try {
    const ports = await readdir("/dev/serial/by-id");
    return ports.some((port) => port.startsWith("usb-MicroPython_Board")) ? "available" : "missing";
  } catch (error) {
    return (error as NodeJS.ErrnoException).code === "ENOENT" ? "missing" : "unknown";
  }
}

async function probeConversation(): Promise<HardwareStatus["conversation"]> {
  try {
    const { stdout } = await exec("systemctl", ["--user", "show", "lux-os.service", "-p", "ActiveState", "--value"], commandOptions);
    const state = stdout.trim();
    return state === "active" ? "active" : /^[a-z]+$/.test(state) ? "inactive" : "unknown";
  } catch {
    return "unknown";
  }
}

async function readStatus(): Promise<HardwareStatus> {
  const [camera, audio, pico, conversation] = await Promise.all([
    probeCamera(), probeAudio(), probePico(), probeConversation(),
  ]);
  return { camera, ...audio, pico, conversation };
}

let cache: { until: number; status: Promise<HardwareStatus> } | undefined;

export function getStatus() {
  if (!cache || Date.now() >= cache.until) {
    cache = { until: Date.now() + 2000, status: readStatus() };
  }
  return cache.status;
}
