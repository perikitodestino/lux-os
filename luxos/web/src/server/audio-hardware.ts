import { execFile } from "node:child_process";
import { promisify } from "node:util";

const exec = promisify(execFile);

export function audioCommand(binary: "pw-dump" | "wpctl", args: string[] = []) {
  return exec(binary, args, {
    timeout: 1800,
    maxBuffer: 2 * 1024 * 1024,
    env: { ...process.env, LC_ALL: "C" },
  });
}

export interface Route {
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

export function findAudioCardIndex(cards: string) {
  const cardId = process.env.LUX_AUDIO_CARD ?? "Device";
  return [...cards.matchAll(/^\s*(\d+)\s+\[([^\]]+)\]/gm)]
    .find((match) => match[2].trim() === cardId)?.[1];
}

export async function readPipeWireCard(card: string) {
  const { stdout } = await audioCommand("pw-dump");
  const objects = JSON.parse(stdout) as AudioObject[];
  const adapter = objects.find(({ info }) =>
    info?.props?.["media.class"] === "Audio/Device" &&
    String(info?.props?.["api.alsa.card"]) === card,
  );
  const node = (mediaClass: "Audio/Sink" | "Audio/Source") => objects.find(({ info }) =>
    adapter && info?.props?.["media.class"] === mediaClass &&
    String(info?.props?.["device.id"]) === String(adapter.id),
  );
  return { adapter, node };
}
