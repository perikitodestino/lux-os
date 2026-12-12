import { useEffect, useState } from "react";

import { unknownStatus, type AudioPort, type HardwareStatus } from "../lib/status";
import SectionCard, { type Section } from "./SectionCard";

function describeAudio(label: string, port: AudioPort) {
  if (port.state === "missing") return `${label}: sin dispositivo`;
  if (port.state === "unknown") return `${label}: estado sin comprobar`;
  const jack = port.jack === "plugged" ? "jack conectado"
    : port.jack === "unplugged" ? "jack desconectado"
    : "jack sin detección";
  return `${label}: puerto disponible · ${jack}`;
}

export default function Dashboard({ initialStatus }: { initialStatus: HardwareStatus }) {
  const [hardware, setHardware] = useState(initialStatus);

  useEffect(() => {
    let active = true;
    let request: AbortController | undefined;
    let timer: ReturnType<typeof setTimeout>;

    async function refresh() {
      request = new AbortController();
      const timeout = setTimeout(() => request?.abort(), 4000);
      try {
        const response = await fetch("/api/status", { cache: "no-store", signal: request.signal });
        if (!response.ok) throw new Error("Status unavailable");
        const update: HardwareStatus = await response.json();
        if (active) setHardware(update);
      } catch {
        if (active) setHardware(unknownStatus);
      } finally {
        clearTimeout(timeout);
        if (active) timer = setTimeout(refresh, 3000);
      }
    }

    timer = setTimeout(refresh, 3000);
    return () => {
      active = false;
      clearTimeout(timer);
      request?.abort();
    };
  }, []);

  const camera = {
    available: { description: "Abre el panel de la cámara de Lux.", statusLabel: "Detectada", href: "/camera/" },
    missing: { description: "La Pi no detecta cámaras CSI ni USB.", statusLabel: "No detectada", href: "/camera/" },
    unavailable: { description: "No se pudo obtener imagen de la cámara.", statusLabel: "Sin señal", href: "/camera/" },
    unknown: { description: "La Pi no pudo comprobar la cámara.", statusLabel: "Sin comprobar" },
  }[hardware.camera];
  const sections: Section[] = [
    { id: "camera", title: "Cámara", ...camera },
    {
      id: "audio", title: "Audio", description: "Estado y volumen de la tarjeta de sonido de Lux.", href: "/audio/",
      details: [describeAudio("Micrófono", hardware.microphone), describeAudio("Altavoces", hardware.speaker)],
    },
    { id: "sensors", title: "Sensores", description: "Lecturas de los sensores conectados.", href: "/sensors/" },
    { id: "drive", title: "Movimiento", description: "Mando GameSir y simulación de tracción.", href: "/drive/" },
    { id: "voice", title: "Conversación", description: "Habla con Lux desde el panel.", href: "/conversation/" },
    { id: "settings", title: "Configuración", description: "Enciende la conversación y elige su modo de voz.", href: "/settings/" },
  ];

  return (
    <>
      <div className="dashboard-heading">
        <h1>Módulos</h1>
        <div className="system-status" aria-label="Estado de Lux">
          <span data-active={hardware.pico === "available"}>
            <span className="status-dot" />
            {hardware.pico === "available" ? "Pico por USB" : hardware.pico === "missing" ? "Pico no detectada" : "Pico sin comprobar"}
          </span>
          <span data-active={hardware.conversation === "active"}>
            <span className="status-dot" />
            {hardware.conversation === "active" ? "Servicio de voz activo" : hardware.conversation === "inactive" ? "Servicio de voz inactivo" : "Servicio de voz sin comprobar"}
          </span>
        </div>
      </div>
      <div className="section-grid" aria-label="Módulos de Lux">
        {sections.map((section) => <SectionCard key={section.id} {...section} />)}
      </div>
    </>
  );
}
