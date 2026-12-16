import { Clock3, Cpu, HardDrive, MemoryStick, Thermometer, Timer, type LucideIcon } from "lucide-react";
import { useOverview } from "../lib/observe";
import { duration, number, services, size, usage, type Overview, type Service } from "../lib/system";

const states = { active: "Activo", inactive: "Detenido", failed: "Error", unknown: "Sin comprobar" };

export default function Diagnostics({ initial }: { initial: Overview }) {
  const system = useOverview(initial);
  const resources: [string, string, LucideIcon, number?][] = [
    ["Procesador", system?.cores ? system.cores + " núcleos" : "—", Cpu],
    ["Frecuencia", system?.frequency ? number(system.frequency / 1000, 2) + " GHz" : "—", Timer],
    ["Temperatura", system?.temperature != null ? number(system.temperature, 1) + " °C" : "—", Thermometer],
    ["Tiempo encendido", system ? duration(system.uptime) : "—", Clock3],
    ["Memoria", system?.memory ? size(system.memory.used) + " de " + size(system.memory.total) : "—", MemoryStick, system?.memory ? usage(system.memory) : undefined],
    ["Almacenamiento", system?.disk ? size(system.disk.used) + " de " + size(system.disk.total) : "—", HardDrive, system?.disk ? usage(system.disk) : undefined],
  ];
  return <div className="stack">
    <section className="panel" id="resources">
      <div className="panel-head"><h2 className="eyebrow">Recursos</h2><span className="muted">{initial.device}</span></div>
      <dl className="resources">
        {resources.map(([name, value, Icon, amount]) => <div className="inset" key={name}>
          <dt><Icon size={16} />{name}</dt><dd>{value}
            {amount != null && <span className="meter"><i style={{ width: amount + "%" }} /></span>}
          </dd>
        </div>)}
      </dl>
    </section>
    <section className="panel" id="services">
      <h2 className="eyebrow">Servicios de LuxOS</h2>
      <div className="details-list">
        {Object.keys(services).map(key => {
          const id = key as Service;
          const state = system?.units[id] ?? "unknown";
          return <div key={key} className="service">
            <div><h3>{services[id]}</h3><p>{id}.service</p></div>
            <span className="chip" data-ok={state === "active"} data-tone={state === "failed" ? "error" : undefined}>{states[state]}</span>
          </div>;
        })}
      </div>
    </section>
  </div>;
}
