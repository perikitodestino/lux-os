import type { AudioPort, HardwareStatus } from "./status";
import type { Overview } from "./system";

export const cameraText = {
  available: "Detectada", missing: "Sin cámara", unavailable: "Sin señal", unknown: "Sin comprobar",
};
export const picoText = { available: "USB detectado", missing: "Sin conexión USB", unknown: "Sin comprobar" };

export function portText(port: AudioPort) {
  if (port.state === "missing") return "Sin dispositivo";
  if (port.state === "unknown") return "Sin comprobar";
  if (port.jack === "unplugged") return "Conector libre";
  return port.jack === "plugged" ? "Conectado" : "Puerto disponible";
}

export function missingAudio(hardware?: HardwareStatus | null) {
  return !!hardware && [hardware.microphone, hardware.speaker].some(p => p.state === "missing" || p.jack === "unplugged");
}

export function issues(system: Overview | null | undefined, hardware: HardwareStatus | null | undefined) {
  if (!system) return [{ title: "Sin conexión con el panel", info: "Se volverá a intentar automáticamente.", href: "/" }];
  const items = [];
  if (Object.values(system.units).includes("failed")) {
    items.push({ title: "Fallo en un servicio", info: "Consulta el diagnóstico de LuxOS.", href: "/system/" });
  }
  if (hardware === null) items.push({ title: "Dispositivos sin comprobar", info: "No se pudo consultar la Pi.", href: "/system/" });
  if (hardware?.camera === "missing" || hardware?.camera === "unavailable") {
    items.push({ title: hardware.camera === "missing" ? "Cámara sin conectar" : "Cámara sin señal", info: "Comprueba la conexión CSI o USB.", href: "/camera/" });
  }
  if (hardware && missingAudio(hardware)) {
    const input = hardware.microphone;
    const output = hardware.speaker;
    items.push({ title: "Audio incompleto", info: "Micro · " + portText(input) + " / Salida · " + portText(output), href: "/audio/" });
  }
  if (hardware?.pico === "missing") {
    items.push({ title: "Pico sin conectar", info: "No se detecta una placa MicroPython por USB.", href: "/system/" });
  }
  if (hardware && [hardware.camera, hardware.microphone.state, hardware.speaker.state, hardware.pico].includes("unknown")) {
    items.push({ title: "Comprobación incompleta", info: "Quedan dispositivos sin verificar.", href: "/system/" });
  }
  return items;
}
