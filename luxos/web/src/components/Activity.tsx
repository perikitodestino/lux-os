import { useSuspended } from "../lib/observe";
import { useState, type KeyboardEvent } from "react";
import { ArrowDownLeft, ArrowUpRight, Network } from "lucide-react";
import { clock, number, size, type Measurement } from "../lib/system";

const bars = 30;
const squares = 60;

// Keep a stable grid while the first readings arrive. A gap isn't a zero.
function windowed(samples: Measurement[], count: number) {
  const values = samples.slice(-count);
  return [...Array<undefined>(count - values.length).fill(undefined), ...values];
}

function useCursor(length: number, step = 1) {
  const [selected, select] = useState<number>();
  const index = selected ?? length - 1;
  function onKeyDown(event: KeyboardEvent) {
    const next: Record<string, number> = {
      ArrowLeft: index - step, ArrowRight: index + step, ArrowUp: index - 1,
      ArrowDown: index + 1, Home: 0, End: length - 1, Escape: length - 1,
    };
    if (Object.hasOwn(next, event.key)) {
      event.preventDefault();
      select(Math.max(0, Math.min(length - 1, next[event.key])));
    }
  }
  return {
    index, select,
    props: {
      tabIndex: 0, role: "slider", "aria-valuemin": 1, "aria-valuemax": length, "aria-valuenow": index + 1,
      onKeyDown, onBlur: () => select(undefined), onPointerLeave: () => select(undefined),
    },
  };
}

export function Processor({ history, cores, frequency }: {
  history: Measurement[]; cores?: number; frequency?: number | null;
}) {
  const paused = useSuspended();
  const values = windowed(history, bars);
  const { index, select, props } = useCursor(bars);
  const latest = values[bars - 1]?.cpu;
  const peak = values.reduce<Measurement | undefined>((top, reading) =>
    (reading?.cpu ?? -1) > (top?.cpu ?? -1) ? reading : top, undefined);
  const max = Math.max(2, Math.ceil(peak?.cpu ?? 0));
  const point = values[index];
  const hint = point?.cpu == null ? "Sin muestra" : clock(point.at) + " · " + number(point.cpu, 1) + " %";
  return (
    <section className="panel processor" aria-labelledby="cpu-title">
      <div className="row cpu-head">
        <div>
          <h2 className="eyebrow" id="cpu-title">Uso de CPU</h2>
          <div className="cpu-value">
            <strong>{latest == null ? "—" : number(latest, 1)}<span> %</span></strong>
            {!!cores && <p>{cores} núcleos</p>}
          </div>
        </div>
        <div>
          <p className="eyebrow">Frecuencia</p>
          <p className="frequency">{frequency ? number(frequency / 1000, 2) : "—"} <span>GHz</span></p>
        </div>
      </div>
      <div className="cpu-graph" {...props} aria-label="Uso de CPU en el último minuto" aria-valuetext={hint}>
        <div className="bar-plot">
          {values.map((reading, i) => (
            <div key={i} className="bar-slot" onPointerEnter={() => select(i)} onClick={() => select(i)}>
              <div className="bar" data-active={index === i} data-empty={reading?.cpu == null}
                style={{ height: (reading?.cpu ?? 0) / max * 100 + "%" }} />
            </div>
          ))}
          <div className="graph-tooltip" style={{
            left: "clamp(58px, " + (index + .5) / bars * 100 + "%, 100% - 58px)",
            bottom: "calc(" + (point?.cpu ?? 0) / max * 100 + "% + 12px)",
          }}>
            {point?.cpu == null ? <span>Sin muestra</span> : <>
              <span className="mono">{clock(point.at)}</span><b>{number(point.cpu, 1)} % de CPU</b>
            </>}
          </div>
        </div>
      </div>
      <div className="axis mono" aria-hidden="true">
        <span>−60 s</span><span>−45 s</span><span>−30 s</span><span>−15 s</span><span>{paused ? "Pausa" : "Ahora"}</span>
      </div>
      <div className="graph-base row mono">
        <span>{peak?.cpu == null ? (history.length ? "Tomando muestras…" : "Sin datos") :
          "Máx. " + number(peak.cpu, 1) + " % · " + clock(peak.at)}</span>
        <span>Último minuto</span>
      </div>
    </section>
  );
}

function sum(reading?: Measurement) {
  return reading?.incoming == null || reading.outgoing == null ? null : reading.incoming + reading.outgoing;
}

export function NetworkActivity({ history }: { history: Measurement[] }) {
  const values = windowed(history, squares);
  const { index, select, props } = useCursor(squares, 5);
  const peak = Math.max(1, ...values.map(value => sum(value) ?? 0));
  const point = values[index];
  const amount = sum(point);
  const hint = amount != null && point ? clock(point.at) + " · " + size(amount, true) : "Sin muestra";
  const [quantity, unit] = amount === null ? ["—", "kB/s"] : size(amount, true).split(" ");
  return (
    <section className="panel network-panel" aria-labelledby="network-title">
      <div className="row">
        <h2 id="network-title" className="eyebrow">Tráfico de red</h2>
        <span className="mono interval">{index === squares - 1 ? "2 min" : point ? clock(point.at) : "—"}</span>
      </div>
      <p className="network-number">{quantity} <span>{unit}</span></p>
      <div className="heat" {...props} aria-label="Tráfico total de red de los últimos dos minutos" aria-valuetext={hint}>
        {values.map((reading, i) => {
          const value = sum(reading);
          const level = value === null ? -1 : !value ? 0 : Math.ceil(Math.sqrt(value / peak) * 5);
          return <div key={i} data-level={level} data-current={i === index}
            onPointerEnter={() => select(i)} onClick={() => select(i)} />;
        })}
      </div>
      <div className="heat-key mono">
        <span>Menos</span>{[0, 1, 2, 3, 4, 5].map(level => <i key={level} data-level={level} />)}<span>Más</span>
      </div>
      <div className="network-foot">
        {point?.incoming != null && point.outgoing != null ? <>
          <span><ArrowDownLeft size={16} /><span><small>Entrada</small>{size(point.incoming, true)}</span></span>
          <span><ArrowUpRight size={16} /><span><small>Salida</small>{size(point.outgoing, true)}</span></span>
        </> : <span><Network size={18} />Sin datos de red</span>}
      </div>
    </section>
  );
}
