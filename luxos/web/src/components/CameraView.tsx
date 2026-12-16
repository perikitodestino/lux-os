import { useSuspended } from "../lib/observe";
import { useEffect, useRef, useState } from "react";
import { ArrowDown, ArrowLeft, ArrowRight, ArrowUp, Camera, CameraOff, ScanFace, Move } from "lucide-react";
import { cameraSource, type CameraSource } from "../lib/camera";
import HandGestures from "./HandGestures";

const directions = [
  { name: "Arriba", icon: ArrowUp, area: "up" },
  { name: "Izquierda", icon: ArrowLeft, area: "left" },
  { name: "Abajo", icon: ArrowDown, area: "down" },
  { name: "Derecha", icon: ArrowRight, area: "right" },
];

type Face = { box: [number, number, number, number] };

export default function CameraView({ initialSource, available }: { initialSource: CameraSource; available: boolean }) {
  const [source, setSource] = useState(initialSource);
  const [connection, setConnection] = useState<"opening" | "live" | "error">(available ? "opening" : "error");
  const [attempt, setAttempt] = useState(0);
  const [takingPhoto, setTakingPhoto] = useState(false);
  const [photoError, setPhotoError] = useState("");
  const [tracking, setTracking] = useState(false);
  const [trackingState, setTrackingState] = useState<"opening" | "searching" | "found" | "error">("opening");
  const [face, setFace] = useState<Face | null>(null);
  const image = useRef<HTMLImageElement>(null);

  const paused = useSuspended();
  const live = !paused && connection === "live";
  const failed = connection === "error";
  useEffect(() => {
    const node = image.current;
    if (paused) {
      if (!failed) setConnection("opening");
      setFace(null);
      setTrackingState("opening");
      return;
    }
    if (!node || failed) return;
    node.src = "/api/camera/stream?source=" + source + "&attempt=" + attempt;
    return () => { node.removeAttribute("src"); };
  }, [attempt, source, paused, failed]);

  useEffect(() => {
    if (!tracking || source !== "usb" || !live) return;
    const stream = new EventSource("/api/camera/tracking");
    stream.onmessage = (event) => {
      const result = JSON.parse(event.data) as Face | null;
      setFace(result);
      setTrackingState(result ? "found" : "searching");
    };
    stream.onerror = () => {
      stream.close();
      setFace(null);
      setTrackingState("error");
    };
    return () => stream.close();
  }, [tracking, source, live]);

  function changeTracking(enabled: boolean) {
    setTracking(enabled);
    setFace(null);
    setTrackingState("opening");
  }

  function reconnect() {
    setPhotoError("");
    setConnection("opening");
    setAttempt((value) => value + 1);
  }

  async function takePhoto() {
    setTakingPhoto(true);
    setPhotoError("");
    try {
      const response = await fetch(`/api/camera/photo?source=${source}`, { cache: "no-store" });
      if (!response.ok) throw new Error("Camera unavailable");
      const url = URL.createObjectURL(await response.blob());
      const link = document.createElement("a");
      const filename = response.headers.get("Content-Disposition")?.match(/filename="([^"]+)"/)?.[1];
      link.href = url;
      link.download = filename ?? "lux.jpg";
      document.body.append(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch {
      setPhotoError("No se pudo hacer la foto. Vuelve a intentarlo.");
    } finally {
      setTakingPhoto(false);
    }
  }

  return (
    <div className="split camera-layout">
      <section className="panel camera-view" aria-label="Vídeo en directo">
        <div className="camera-source">
          <label className="eyebrow" htmlFor="camera-source">Fuente de vídeo</label>
          <select
            id="camera-source"
            disabled={takingPhoto || paused}
            value={source}
            onChange={(event) => {
              const next = cameraSource(event.target.value);
              changeTracking(false);
              setSource(next);
              reconnect();
              const url = new URL(window.location.href);
              url.searchParams.set("source", next);
              window.history.replaceState(window.history.state, "", url);
            }}
          >
            <option value="csi">CSI</option>
            <option value="usb">USB</option>
          </select>
        </div>
        <div className="camera-frame" data-source={source}>
          {paused ? (
            <div className="camera-feedback">Vídeo en pausa</div>
          ) : connection === "error" ? (
            <div className="camera-feedback">
              <CameraOff size={32} aria-hidden="true" />
              <p>No se pudo abrir la cámara {source.toUpperCase()}.</p>
              <button type="button" className="btn" onClick={reconnect}>Reintentar</button>
            </div>
          ) : (
            <img
              key={`${source}-${attempt}`}
              ref={image}
              alt="Imagen en directo de la cámara de Lux"
              onLoad={() => setConnection("live")}
              onError={() => {
                setFace(null);
                setTrackingState("opening");
                setConnection("error");
              }}
            />
          )}
          {tracking && live && face && (
            <svg className="camera-overlay" viewBox="0 0 1280 720" aria-hidden="true">
              <rect
                x={face.box[0] * 1280}
                y={face.box[1] * 720}
                width={face.box[2] * 1280}
                height={face.box[3] * 720}
                rx={10}
                vectorEffect="non-scaling-stroke"
              />
            </svg>
          )}
        </div>
        <div className="camera-toolbar">
          <span className="chip camera-connection" data-ok={live} role="status">
            <i className="dot" data-ok={live} />
            {paused ? "En pausa" : connection === "opening" ? "Conectando…" : connection === "live" ? "En directo" : "Sin señal"}
          </span>
          <button type="button" className="btn primary" disabled={takingPhoto || !live} onClick={takePhoto}>
            <Camera size={19} aria-hidden="true" />
            {takingPhoto ? "Haciendo foto…" : "Hacer foto"}
          </button>
          {photoError && <p className="error" role="alert">{photoError}</p>}
        </div>
      </section>

      <aside className="stack camera-options" aria-label="Opciones de cámara">
        <section className="panel camera-option">
          <div className="camera-option-title"><h2><ScanFace size={18} />Seguimiento facial</h2></div>
          <label className="toggle">
            <input type="checkbox" role="switch" disabled={source !== "usb" || (!live && !tracking)}
              checked={tracking} onChange={(event) => changeTracking(event.target.checked)} />
            Activar seguimiento
          </label>
          <p className="face-status" role="status">
            {source !== "usb" ? "Disponible con la cámara USB" : !tracking ? "Desactivado" : !live ? "Sin vídeo USB" : {
              opening: "Iniciando seguimiento…", searching: "Buscando cara",
              found: "Siguiendo cara", error: "Seguimiento sin señal",
            }[trackingState]}
          </p>
        </section>
        <HandGestures key={source} usb={source === "usb"} live={live} />
        <section className="panel camera-option">
          <div className="camera-option-title">
            <h2><Move size={18} />Movimiento</h2>
            <span className="chip">En desarrollo</span>
          </div>
          <div className="direction-pad" aria-label="Dirección">
            {directions.map(({ name, icon: Icon, area }) => (
              <button key={area} type="button" disabled style={{ gridArea: area }} aria-label={name}>
                <Icon size={20} aria-hidden="true" />
              </button>
            ))}
          </div>
        </section>
      </aside>
    </div>
  );
}
