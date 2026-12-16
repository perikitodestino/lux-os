import { ArrowRight, Camera, CircuitBoard, Mic, Volume2 } from "lucide-react";
import { cameraText, picoText, portText } from "../lib/device";
import { useAudio, useHardware } from "../lib/observe";
import { unknownStatus, type AudioPort, type HardwareStatus } from "../lib/status";

function connection(port: AudioPort) {
  if (port.state !== "available") return port.state === "missing" ? "No aparece en la tarjeta de sonido" : "Esperando información de la Pi";
  if (port.jack === "unknown") return "La tarjeta no indica si hay un jack conectado";
  return port.jack === "plugged" ? "Jack conectado" : "Jack desconectado";
}

export default function Devices({ initial, all = false, link = false }: {
  initial?: HardwareStatus; all?: boolean; link?: boolean;
}) {
  const hardware = useHardware(initial, all);
  const audio = useAudio(initial, !all);
  const { speaker, microphone, pico, camera } = (all ? hardware : audio) ?? unknownStatus;
  const rows = [
    { name: "Micrófono", icon: Mic, state: portText(microphone), ok: microphone.state === "available" && microphone.jack !== "unplugged", info: connection(microphone) },
    { name: "Altavoces", icon: Volume2, state: portText(speaker), ok: speaker.state === "available" && speaker.jack !== "unplugged", info: connection(speaker) },
    ...(all ? [
      { name: "Cámara", icon: Camera, state: cameraText[camera], ok: camera === "available", info: "CSI o USB" },
      { name: "Pico", icon: CircuitBoard, state: picoText[pico], ok: pico === "available", info: "MicroPython por USB · Modelo sin verificar" },
    ] : []),
  ];
  return <section className="panel" aria-labelledby="devices-title">
    <h2 className="eyebrow" id="devices-title">{all ? "Periféricos" : "Dispositivos de audio"}</h2>
    <div className="details-list">
      {rows.map(({ name, icon: Icon, state, ok, info }) => <div key={name}>
        <span className="tile-icon"><Icon size={17} /></span>
        <div><h3>{name}</h3><p>{info}</p></div>
        <span className="device-state" data-ok={ok}><i className="dot" data-ok={ok} />{state}</span>
      </div>)}
    </div>
    {link && <div className="panel-foot"><a className="link" href="/audio/">Ajustar volumen<ArrowRight size={15} /></a></div>}
  </section>;
}
