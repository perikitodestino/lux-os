import { pollUpdates } from "../lib/updates";
import { useSuspended } from "../lib/observe";
import { useEffect, useRef, useState } from "react";

import { driveState, stopped, type Sample } from "../lib/drive";

const offline = { link: "offline" };
const motion: Record<string, string> = {
  left: "Rotación izquierda", right: "Rotación derecha",
  idle: "Parado", brake: "Frenando", forward: "Avance", reverse: "Marcha atrás",
  turn: "Giro en marcha", rotate: "Rotación en parado", "await-neutral": "Centra el stick izquierdo",
};
const buttons = ["Y", "X", "B", "A"] as const;

export default function DrivePanel() {
  const [sample, setSample] = useState<Sample>(offline);
  const car = useRef<HTMLDivElement>(null);
  const track = useRef<HTMLDivElement>(null);
  const wheels = useRef(stopped);
  const position = useRef({ x: 0, y: 0, angle: 0 });
  const { fresh, connected, commands, bytes, active, label } = driveState(sample);

  useEffect(() => { wheels.current = commands; }, [commands]);

  const paused = useSuspended();
  const [draft, setDraft] = useState<number>();
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");
  const limit = draft ?? sample.limit;
  async function applyLimit() {
    if (draft === undefined || pending) return;
    setPending(true);
    setError("");
    try {
      const response = await fetch("/api/drive", {
        method: "PATCH", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ limit: draft }), signal: AbortSignal.timeout(3500),
      });
      if (!response.ok) throw new Error();
      setSample(await response.json());
      setDraft(undefined);
    } catch {
      setError("La Pico no ha confirmado el cambio. Comprueba el límite activo.");
    } finally {
      setPending(false);
    }
  }
  useEffect(() => {
    let delay = 800;
    return pollUpdates(async signal => {
      try {
        const response = await fetch("/api/drive", {
          signal: AbortSignal.any([signal, AbortSignal.timeout(650)]), cache: "no-store",
        });
        if (!response.ok) throw new Error("Drive unavailable");
        const data = await response.json() as Sample;
        if (signal.aborted) return;
        delay = data.link === "offline" ? 800 : 55;
        setSample(data);
      } catch {
        if (!signal.aborted) setSample(offline);
        delay = 800;
      }
    }, () => delay);
  }, []);

  useEffect(() => {
    if (paused) {
      wheels.current = stopped;
      return;
    }
    let previous = performance.now();
    let frame: number;
    function draw(now: number) {
      const dt = Math.min(0.05, (now - previous) / 1000);
      previous = now;
      const [frontLeft, frontRight, rearLeft, rearRight] = wheels.current;
      const left = (frontLeft + rearLeft) / 2;
      const right = (frontRight + rearRight) / 2;
      const pose = position.current;
      pose.angle += (left - right) * 0.018 * dt;
      const speed = (left + right) * 0.45;
      const width = Math.max(0, ((track.current?.clientWidth ?? 0) - 80) / 2);
      pose.x = Math.max(-width, Math.min(width, pose.x + Math.sin(pose.angle) * speed * dt));
      pose.y = Math.max(-80, Math.min(80, pose.y - Math.cos(pose.angle) * speed * dt));
      if (car.current) car.current.style.transform = "translate(" + pose.x + "px," + pose.y + "px) rotate(" + pose.angle + "rad)";
      frame = requestAnimationFrame(draw);
    }
    frame = requestAnimationFrame(draw);
    return () => cancelAnimationFrame(frame);
  }, [paused]);

  const stick = (index: number, label: string) => <div>
    <div className="stick" aria-hidden="true"><i style={{
      transform: "translate(" + ((bytes?.[index] ?? 128) - 128) / 5 + "px," + ((bytes?.[index + 1] ?? 128) - 128) / 5 + "px)",
    }} /></div>
    <small>{label}<b>{bytes ? bytes[index] + ", " + bytes[index + 1] : "—"}</b></small>
  </div>;

  return <div className="drive-grid">
      <section className="panel gamepad">
        <div className="panel-head"><h2 className="eyebrow">GameSir G7 Pro</h2>
          <p className="chip" role="status" data-ok={connected}>
            <i className="dot" data-ok={connected} />{label}
          </p>
        </div>
        <div className="pad-body">
          {stick(0, "Izquierdo")}
          <div className="pad-face" role="group" aria-label="Botones A, B, X e Y">
            {buttons.map((name, i) => <span key={name}
              style={{gridColumn:[2,1,3,2][i],gridRow:[1,2,2,3][i]}}
              data-down={active.includes(name)}>{name}</span>)}
          </div>
          {stick(2, "Derecho")}
        </div>
        <div className="drive-info">
          <div className="row"><span>Botones</span><strong>{active.length ? active.join(" · ") : connected ? "Sin pulsaciones" : "—"}</strong></div>
          <div className="row"><span>Control</span><strong>{!connected ? "Sin mando" : sample.armed ? "Habilitado" : "Esperando punto neutro"}</strong></div>
        </div>
        <div className="panel-foot"><span>Mantén A y mueve el stick izquierdo · B para frenar</span></div>
      </section>
      <section className="panel traction">
        <div className="panel-head"><h2 className="eyebrow">Tracción · {sample.transport ?? "Pico 2 W"}</h2>
          <span className="chip">{fresh ? motion[sample.mode ?? "idle"] ?? "Parado" : "Sin datos"}</span>
        </div>
        <div className="drive-limit">
          <div className="row"><label htmlFor="power">Potencia máxima</label>
            <strong>{limit === undefined ? "—" : limit + " %"}</strong></div>
          <input id="power" type="range" min="0" max="100" step="1" value={limit ?? 0}
            disabled={pending || paused || sample.limit === undefined}
            onChange={event => { setDraft(event.currentTarget.valueAsNumber); setError(""); }} />
          <div className="row"><span>Activo · {sample.limit === undefined ? "—" : sample.limit + " %"}</span>
            <button type="button" className="btn" onClick={applyLimit}
              disabled={pending || paused || sample.limit === undefined || draft === undefined || draft === sample.limit}>
              {pending ? "Aplicando…" : "Aplicar"}
            </button></div>
          {limit !== undefined && limit > 75 && <p role="status">Potencia alta. Superas el 75 %.</p>}
          {error && <p role="alert">{error}</p>}
        </div>
        <div className="drive-track" ref={track} role="img" aria-label="Vista superior del robot virtual">
          <div className="drive-car" ref={car}><img width={22} height={22} alt="" src="/lux.svg" />
            {commands.map((value, i) => <i key={i} className="drive-wheel" style={{
              left: i % 2 === 0 ? "-.48rem" : undefined, right: i % 2 === 1 ? "-.48rem" : undefined,
              top: i < 2 ? ".2rem" : undefined, bottom: i >= 2 ? ".2rem" : undefined,
              animationDuration: (65 / Math.max(1, Math.abs(value))) + "s",
              animationDirection: value < 0 ? "reverse" : "normal",
              animationPlayState: !paused && value ? "running" : "paused",
            }} />)}
          </div>
        </div>
        <div className="drive-readings">
          {commands.map((value, i) => <div key={i}>
            <span>{["Del. izq.", "Del. der.", "Tras. izq.", "Tras. der."][i]}</span>
            <strong>{fresh ? value + " %" : "—"}</strong>
            <div className="wheel-power">
              <i style={{ left: Math.min(50, 50 + value / 2) + "%", width: Math.abs(value) / 2 + "%" }} />
            </div>
          </div>)}
        </div>
        <div className="panel-foot">
          <span>Consignas de la Pico · Sin medición de velocidad</span>
          <button type="button" className="btn" onClick={() => { position.current = { x: 0, y: 0, angle: 0 }; }}>Centrar simulación</button>
        </div>
      </section>
    </div>;
}
