import { VolumeX } from "lucide-react";
import { useAudio } from "../lib/observe";
import type { HardwareStatus } from "../lib/status";
import VolumeControl from "./VolumeControl";

export default function AudioMixer({ initial }: { initial: HardwareStatus }) {
  const hardware = useAudio(initial);
  if (!hardware || hardware.speaker.state === "missing") return (
    <section className="panel volume-panel">
      <div className="audio-title"><span className="tile-icon"><VolumeX size={18} /></span>
        <div><h2>Altavoces</h2><p>Tarjeta de sonido USB de Lux</p></div>
      </div>
      <div className="inset">
        <h3>{hardware ? "Sin salida de audio" : "No se pudo consultar la salida"}</h3>
        <p>El control de volumen aparecerá cuando la Pi detecte la tarjeta.</p>
      </div>
    </section>
  );
  return <VolumeControl />;
}
