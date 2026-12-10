import { useEffect, useRef, useState } from "react";
import { ArrowDown, ArrowLeft, ArrowRight, ArrowUp, Camera, ScanFace } from "lucide-react";
import { cameraSource, type CameraSource } from "../lib/camera";

const directions = [
  { name: "Arriba", icon: ArrowUp, area: "up" },
  { name: "Izquierda", icon: ArrowLeft, area: "left" },
  { name: "Abajo", icon: ArrowDown, area: "down" },
  { name: "Derecha", icon: ArrowRight, area: "right" },
];

export default function CameraView({ initialSource }: { initialSource: CameraSource }) {
  const [source, setSource] = useState(initialSource);
  const [connection, setConnection] = useState<"opening" | "live" | "error">("opening");
  const [attempt, setAttempt] = useState(0);
  const [takingPhoto, setTakingPhoto] = useState(false);
  const [photoError, setPhotoError] = useState("");
  const image = useRef<HTMLImageElement>(null);

  useEffect(() => {
    if (image.current?.naturalWidth) setConnection("live");
    else if (image.current?.complete) setConnection("error");
  }, [attempt, source]);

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
    <div className="camera-layout">
      <section className="camera-view" aria-label="Vídeo en directo">
        <div className="camera-source">
          <label htmlFor="camera-source">Cámara</label>
          <select
            id="camera-source"
            className="camera-button"
            value={source}
            onChange={(event) => {
              const next = cameraSource(event.target.value);
              setSource(next);
              reconnect();
              const url = new URL(window.location.href);
              url.searchParams.set("source", next);
              window.history.replaceState(null, "", url);
            }}
          >
            <option value="csi">CSI</option>
            <option value="usb">USB</option>
          </select>
        </div>
        <div className="camera-frame" data-source={source}>
          {connection === "error" ? (
            <div className="camera-feedback">
              <Camera size={35} aria-hidden="true" />
              <p>No se pudo abrir la cámara.</p>
              <button type="button" className="camera-button" onClick={reconnect}>Reintentar</button>
            </div>
          ) : (
            <img
              key={`${source}-${attempt}`}
              ref={image}
              src={`/api/camera/stream?source=${source}&attempt=${attempt}`}
              alt="Imagen en directo de la cámara de Lux"
              onLoad={() => setConnection("live")}
              onError={() => setConnection("error")}
            />
          )}
        </div>
        <div className="camera-toolbar">
          <span className={`camera-connection ${connection}`} role="status">
            <span className="status-dot" />
            {connection === "opening" ? "Conectando…" : connection === "live" ? "En directo" : "Sin señal"}
          </span>
          <button type="button" className="camera-button photo-button" disabled={takingPhoto || connection === "error"} onClick={takePhoto}>
            <Camera size={19} aria-hidden="true" />
            {takingPhoto ? "Haciendo foto…" : "Hacer foto"}
          </button>
          {photoError && <p className="camera-warning" role="alert">{photoError}</p>}
        </div>
      </section>

      <aside className="camera-options" aria-label="Opciones de cámara">
        <section className="camera-option">
          <div className="camera-option-title">
            <h2>Movimiento</h2>
            <span className="camera-off">Desactivado</span>
          </div>
          <div className="direction-pad" aria-label="Dirección">
            {directions.map(({ name, icon: Icon, area }) => (
              <button key={area} type="button" disabled style={{ gridArea: area }} aria-label={name}>
                <Icon size={20} aria-hidden="true" />
              </button>
            ))}
          </div>
        </section>
        <section className="camera-option face-option">
          <ScanFace size={23} aria-hidden="true" />
          <div>
            <h2>Reconocimiento facial</h2>
            <label><input type="checkbox" disabled checked={false} /> Desactivado</label>
          </div>
        </section>
      </aside>
    </div>
  );
}
