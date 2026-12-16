import { useEffect, useRef, useState } from "react";

import { driveState, stopped, type Sample } from "../lib/drive";

const offline = { link: "offline" };
const motion: Record<string, string> = {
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

  useEffect(() => {
    let running = true;
    let timer: ReturnType<typeof setTimeout>;
    let controller: AbortController;
    async function read() {
      if (document.hidden) return;
      let delay = 800;
      const request = controller = new AbortController();
      const timeout = setTimeout(() => request.abort(), 650);
      try {
        const response = await fetch("/api/drive", { signal: request.signal, cache: "no-store" });
        if (!response.ok) throw new Error("Drive unavailable");
        const data = await response.json() as Sample;
        delay = data.link === "offline" ? 800 : 55;
        if (running && controller === request && !document.hidden) setSample(data);
      } catch {
        if (running && controller === request) setSample(offline);
      } finally {
        clearTimeout(timeout);
        if (running && controller === request && !document.hidden) timer = setTimeout(read, delay);
      }
    }
    function visible() {
      controller?.abort();
      clearTimeout(timer);
      if (document.hidden) {
        setSample(offline);
      } else {
        void read();
      }
    }
    void read();
    document.addEventListener("visibilitychange", visible);
    return () => {
      running = false;
      clearTimeout(timer);
      controller?.abort();
      document.removeEventListener("visibilitychange", visible);
    };
  }, []);

  useEffect(() => {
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
  }, []);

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
        <div className="panel-foot"><span>Stick izquierdo para mover · B para frenar</span></div>
      </section>
      <section className="panel traction">
        <div className="panel-head"><h2 className="eyebrow">Simulación de tracción</h2>
          <span className="chip">{fresh ? motion[sample.mode ?? "idle"] ?? "Parado" : "Sin datos"}</span>
        </div>
        <div className="drive-track" ref={track} role="img" aria-label="Vista superior del robot virtual">
          <div className="drive-car" ref={car}><img width={22} height={22} alt="" src="/lux.svg" />
            {commands.map((value, i) => <i key={i} className="drive-wheel" style={{
              left: i % 2 === 0 ? "-.48rem" : undefined, right: i % 2 === 1 ? "-.48rem" : undefined,
              top: i < 2 ? ".2rem" : undefined, bottom: i >= 2 ? ".2rem" : undefined,
              animationDuration: (65 / Math.max(1, Math.abs(value))) + "s",
              animationDirection: value < 0 ? "reverse" : "normal",
              animationPlayState: value ? "running" : "paused",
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
