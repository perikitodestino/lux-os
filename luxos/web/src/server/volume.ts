import { readFile } from "node:fs/promises";

import { audioCommand, findAudioCardIndex, readPipeWireCard } from "./audio-hardware";

type VolumeChange = { volume: number } | { muted: boolean } | { delta: number } | { toggleMute: true };

export async function controlVolumeId() {
  const card = findAudioCardIndex(await readFile("/proc/asound/cards", "utf8"));
  if (card === undefined) throw new Error("Tarjeta de Lux no detectada");
  const { node } = await readPipeWireCard(card);
  const sink = node("Audio/Sink");
  if (!sink || !Number.isSafeInteger(sink.id)) throw new Error("Salida de Lux no detectada");
  return String(sink.id);
}

export async function controlVolume(change?: VolumeChange) {
  const id = await controlVolumeId();

  if (change) {
    if ("volume" in change || "delta" in change) {
      const value = "volume" in change ? `${change.volume}%`
        : `${Math.abs(change.delta)}%${change.delta > 0 ? "+" : "-"}`;
      await audioCommand("wpctl", ["set-volume", "--limit", "1.0", id, value]);
    } else {
      await audioCommand("wpctl", ["set-mute", id, "toggleMute" in change ? "toggle" : change.muted ? "1" : "0"]);
    }
  }
  const { stdout } = await audioCommand("wpctl", ["get-volume", id]);
  const match = /^Volume:\s+(\d+(?:\.\d+)?)(\s+\[MUTED\])?\s*$/.exec(stdout);
  if (!match) throw new Error("Volumen de Lux no disponible");
  return { volume: Math.round(Number(match[1]) * 100), muted: Boolean(match[2]) };
}
