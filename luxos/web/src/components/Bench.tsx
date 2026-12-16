import { useEffect, useState } from "react";
import { ArrowRight, Gamepad2 } from "lucide-react";
import { experiments } from "../lib/catalog";

type Feed = "live" | "idle" | "lost" | "pending";
const label = { live: "Con señal", idle: "Sin lecturas", lost: "Sin conexión", pending: "Consultando…" };

async function inspect(feed: string, signal: AbortSignal): Promise<Feed> {
  const response = await fetch(feed, { cache: "no-store", signal });
  if (!response.ok) return "lost";
  const sample = await response.json();
  if (sample?.state === "live" || sample?.dht11?.state === "live" || Number.isFinite(sample?.high)) return "live";
  return "idle";
}

export default function Bench() {
  const [values, setValues] = useState<Feed[]>([]);
  const [onlyActive, setOnlyActive] = useState(false);
  useEffect(() => {
    let timer: ReturnType<typeof setTimeout>;
    let controller: AbortController | undefined;
    async function refresh() {
      clearTimeout(timer);
      controller?.abort();
      if (document.hidden) return;
      const request = controller = new AbortController();
      const signal = AbortSignal.any([request.signal, AbortSignal.timeout(3000)]);
      const result = await Promise.all(experiments.map(item => inspect(item.feed, signal).catch(() => "lost" as const)));
      if (request.signal.aborted) return;
      setValues(result);
      timer = setTimeout(refresh, 3000);
    }
    void refresh();
    document.addEventListener("visibilitychange", refresh);
    return () => {
      controller?.abort();
      clearTimeout(timer);
      document.removeEventListener("visibilitychange", refresh);
    };
  }, []);
  const count = values.filter(v => v === "live").length;
  return <div className="stack">
    <section className="panel bench">
      <div className="panel-head">
        <h2 className="eyebrow">Pruebas de sensores</h2>
        <div className="segments" role="group" aria-label="Filtrar pruebas">
          <button type="button" aria-pressed={!onlyActive} onClick={() => setOnlyActive(false)}>Todas · {experiments.length}</button>
          <button type="button" aria-pressed={onlyActive} onClick={() => setOnlyActive(true)}>Con señal · {values.length ? count : "—"}</button>
        </div>
      </div>
      <div className="bench-list">
        {experiments.map(({ title, href, icon: Icon, equipment, description }, i) => {
          const state = values[i] ?? "pending";
          return onlyActive && state !== "live" ? null : <a className="bench-entry" href={href} key={href}>
            <span className="tile-icon"><Icon size={20} /></span>
            <div className="bench-copy">
              <h3>{title}<span className="mono">{equipment}</span></h3>
              <p>{description}</p>
            </div>
            <span className="chip" data-ok={state === "live"}><i className="dot" data-ok={state === "live"} />{label[state]}</span>
            <ArrowRight size={17} />
          </a>;
        })}
        {onlyActive && count === 0 && <div className="no-signals" role="status">
          <h3>{values.length ? "No hay pruebas con señal" : "Consultando el banco…"}</h3>
          <button type="button" className="btn" onClick={() => setOnlyActive(false)}>Ver todas las pruebas</button>
        </div>}
      </div>
    </section>
    <a className="panel lab-crosslink" href="/games/">
      <Gamepad2 size={21} />
      <div><h3>Juegos de banco</h3><p>El sensor táctil de GP16 controla a Chispa.</p></div>
      <ArrowRight size={17} />
    </a>
  </div>;
}
