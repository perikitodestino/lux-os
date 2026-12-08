import { useEffect, useRef, useState } from "react";

type Sample = { link: string; report?: string; age?: number; buttons?: string[]; wheels?: number[]; mode?: string };
const offline = { link: "offline" };
const stopped = [0, 0, 0, 0];
const neutral = [128, 128, 128, 128, 8, 0];
const labels: Record<string, string> = {
  offline: "Pico sin señal USB", searching: "Buscando GameSir", scanning: "Buscando GameSir",
  "scan-stop": "Buscando GameSir", connecting: "Conectando por Bluetooth",
  connected: "GameSir conectado",
};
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
  const commands = sample.wheels ?? stopped;
  const bytes = sample.link === "connected" && sample.report
    ? (sample.report.match(/../g) ?? []).map((value) => parseInt(value, 16)) : neutral;
  const active = sample.link === "connected" ? sample.buttons ?? [] : [];

  useEffect(() => { wheels.current = commands; }, [commands]);

  useEffect(() => {
    let running = true;
    let timer: ReturnType<typeof setTimeout>;
    let controller: AbortController;
    async function read() {
      controller = new AbortController();
      const timeout = setTimeout(() => controller.abort(), 650);
      try {
        const response = await fetch("/api/drive", { signal: controller.signal });
        if (!response.ok) throw new Error("Drive unavailable");
        const data = await response.json() as Sample;
        if (running) setSample(data);
      } catch {
        if (running) setSample(offline);
      } finally {
        clearTimeout(timeout);
        if (running) timer = setTimeout(read, 55);
      }
    }
    void read();
    return () => { running = false; clearTimeout(timer); controller?.abort(); };
  }, []);

  useEffect(() => {
    let previous = performance.now();
    let frame: number;
    function draw(now: number) {
      const dt = Math.min(0.05, (now - previous) / 1000);
      previous = now;
      const [left, right] = wheels.current;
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
    <div className="stick" aria-label={label}><i style={{
      transform: "translate(" + (bytes[index] - 128) / 5 + "px," + (bytes[index + 1] - 128) / 5 + "px)",
    }} /></div>
    <small>{label} · {bytes[index]}, {bytes[index + 1]}</small>
  </div>;

  return <section className="drive-panel">
    <h1>Movimiento</h1>
    <p className="drive-status" data-connected={sample.link === "connected"}>{labels[sample.link] ?? sample.link}</p>
    <div className="drive-grid">
      <section className="drive-card">
        <h2>Mando</h2>
        <div className="pad-body">
          {stick(0, "Izquierdo")}
          <div className="pad-face" aria-label="Botones A, B, X e Y">
            {buttons.map((name, i) => <span key={name}
              style={{gridColumn:[2,1,3,2][i],gridRow:[1,2,2,3][i]}}
              data-down={active.includes(name)}>{name}</span>)}
          </div>
          {stick(2, "Derecho")}
        </div>
        <p>{active.length ? "Pulsado · " + active.join(" · ") : "Sin pulsaciones"}</p>
      </section>
      <section className="drive-card">
        <h2>Simulación de tracción</h2>
        <div className="drive-track" ref={track} aria-label="Vista superior del coche virtual">
          <div className="drive-car" ref={car}>▲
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
          {commands.map((value, i) => <span key={i}>{["Del. izq.", "Del. der.", "Tras. izq.", "Tras. der."][i]} {value}%</span>)}
        </div>
        <div className="drive-pose">
          <span>{motion[sample.mode ?? "idle"] ?? "Parado"} · B para frenar</span>
          <button type="button" onClick={() => { position.current = { x: 0, y: 0, angle: 0 }; }}>Centrar coche</button>
        </div>
      </section>
    </div>
  </section>;
}
