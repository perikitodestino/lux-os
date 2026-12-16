import {
  Activity, ArrowRight, ArrowUpRight, AudioLines, Camera, Clock3, Gauge, MemoryStick,
  MessagesSquare, Server, Thermometer, type LucideIcon,
} from "lucide-react";
import { cameraText, missingAudio, portText } from "../lib/device";
import { driveState, type Sample } from "../lib/drive";
import { resource, useHardware, useOverview } from "../lib/observe";
import { unknownStatus, type HardwareStatus } from "../lib/status";
import { duration, number, services, size, usage, type Overview } from "../lib/system";
import VolumeControl from "./VolumeControl";
import { NetworkActivity, Processor } from "./Activity";

const useDriveLink = resource<Sample>("/api/drive", 1500);

function Metric({ title, icon: Icon, value, note, href }: {
  title: string; icon: LucideIcon; value: string; note: string; href: string;
}) {
  return <a className="panel metric" href={href}>
    <div className="row"><h2 className="eyebrow">{title}</h2><span className="tile-icon"><Icon size={16} /></span></div>
    <p>{value}</p><small>{note}</small>
  </a>;
}

function QuickLinks({ hardware, units }: { hardware: HardwareStatus; units?: Overview["units"] }) {
  const { microphone, speaker, camera, pico } = hardware;
  const movement = driveState(useDriveLink(undefined, !!units && pico !== "missing"));
  const audio = speaker.state === "available" && speaker.jack !== "unplugged";
  const voice = units?.["lux-voice"] ?? hardware.conversation;
  const links = [
    { title: "Conversación", href: "/conversation/", icon: MessagesSquare, ok: voice === "active" && !missingAudio(hardware),
      status: voice === "active" ? missingAudio(hardware) ? "Falta audio" : "Activa" : voice === "inactive" ? "Apagada" : voice === "failed" ? "Error" : "Sin comprobar",
      text: voice === "active" ? "Servicio de voz activo" : "Control de voz" },
    { title: "Cámara", href: "/camera/", icon: Camera, ok: camera === "available", status: cameraText[camera],
      text: "Vídeo, fotos y reconocimiento" },
    { title: "Audio", href: "/audio/", icon: AudioLines, ok: audio,
      status: portText(speaker), text: "Micrófono · " + portText(microphone).toLowerCase() },
    { title: "Movimiento", href: "/drive/", icon: Gauge, ok: movement.connected,
      status: pico === "missing" ? "Sin conexión USB" : movement.label, text: "GameSir y simulación de ruedas" },
  ];
  return <section className="panel shortcuts" aria-labelledby="shortcuts-title">
    <div className="row">
      <h2 className="eyebrow" id="shortcuts-title">Accesos rápidos</h2>
      <span className="mono">Estado</span>
    </div>
    <div className="shortcut-list">
      {links.map(({ title, href, icon: Icon, ok, status, text }) =>
        <div key={href} className="quick-row">
          <div className="tile-icon"><Icon size={17} /></div>
          <div><h3><a href={href}>{title}</a></h3><p>{text}</p></div>
          {href === "/audio/" && audio ? <VolumeControl compact /> :
            <span className="availability" data-ok={ok}><i className="dot" data-ok={ok} />{status}</span>}
          <ArrowUpRight className="shortcut-arrow" size={16} />
        </div>)}
    </div>
    <div className="panel-foot">
      <span className="inline"><Activity size={16} />Estado del sistema</span>
      <a className="btn primary" href="/system/">Ver diagnóstico<ArrowRight size={16} /></a>
    </div>
  </section>;
}

export default function Dashboard({ initial, initialStatus }: { initial: Overview; initialStatus: HardwareStatus }) {
  const system = useOverview(initial, true);
  const status = useHardware(initialStatus);
  const memory = system?.memory;
  const count = Object.values(system?.units ?? {}).filter(value => value === "active").length;
  const complete = system && !Object.values(system.units).includes("unknown");
  const history = system?.history ?? [];
  return (
    <div className="overview">
      <Processor history={history} cores={system?.cores} frequency={system?.frequency} />
      <section className="metrics" aria-label="Recursos del equipo">
        <Metric icon={Thermometer} title="Temperatura" href="/system/#resources"
          value={system?.temperature == null ? "—" : number(system.temperature, 1) + " °C"}
          note={system?.temperature == null ? "Sin lectura" : "Procesador"} />
        <Metric icon={MemoryStick} title="Memoria" href="/system/#resources"
          value={memory ? usage(memory) + " %" : "—"}
          note={memory ? size(memory.used) + " de " + size(memory.total) : "Sin lectura"} />
        <Metric icon={Clock3} title="Encendido" href="/system/#resources"
          value={system ? duration(system.uptime) : "—"} note="Desde el arranque" />
        <Metric icon={Server} title="Servicios" href="/system/#services"
          value={complete ? count + "/" + Object.keys(services).length : "—"} note={complete ? "En ejecución" : "Sin comprobar"} />
      </section>
      <QuickLinks hardware={system ? status ?? unknownStatus : unknownStatus} units={system?.units} />
      <NetworkActivity history={history} />
    </div>
  );
}
