import { useEffect, useState } from "react";
import { Hand } from "lucide-react";

type GestureSample = { count: number; active: boolean; hand: boolean };
type GestureState = "opening" | "searching" | "hand" | "detected" | "error";
const storageKey = "lux-camera-middle-finger-count";
const labels: Record<GestureState, string> = {
  opening: "Iniciando detección…",
  searching: "Buscando mano",
  hand: "Mano detectada",
  detected: "Peineta detectada",
  error: "Detección sin señal",
};

export default function HandGestures({ usb, live }: { usb: boolean; live: boolean }) {
  const [enabled, setEnabled] = useState(false);
  const [status, setStatus] = useState<GestureState>("opening");
  const [total, setTotal] = useState<number | null>(null);

  useEffect(() => {
    try {
      const saved = Number(sessionStorage.getItem(storageKey));
      setTotal(Number.isSafeInteger(saved) && saved >= 0 ? saved : 0);
    } catch {
      setTotal(0);
    }
  }, []);

  useEffect(() => {
    if (total === null) return;
    try {
      sessionStorage.setItem(storageKey, String(total));
    } catch {
      // The counter remains available in memory when the browser blocks storage.
    }
  }, [total]);

  useEffect(() => {
    if (!enabled || !usb || !live) return;
    const stream = new EventSource("/api/camera/gestures");
    let seen = 0;
    stream.onmessage = (event) => {
      const sample = JSON.parse(event.data) as GestureSample;
      if (sample.count > seen) {
        const increment = sample.count - seen;
        seen = sample.count;
        setTotal((value) => (value ?? 0) + increment);
      }
      setStatus(sample.active ? "detected" : sample.hand ? "hand" : "searching");
    };
    stream.onerror = () => {
      stream.close();
      setStatus("error");
    };
    return () => stream.close();
  }, [enabled, usb, live]);

  return (
    <section className="panel camera-option">
        <div className="camera-option-title"><h2><Hand size={18} />Gestos</h2></div>
        <label className="toggle">
          <input
            type="checkbox" role="switch"
            disabled={!usb || (!live && !enabled)}
            checked={enabled}
            onChange={(event) => {
              setEnabled(event.target.checked);
              setStatus("opening");
            }}
          />
          Detectar peinetas
        </label>
        <p className="face-status" role="status" data-detected={enabled && live && status === "detected"}>
          {!usb ? "Disponible con la cámara USB" : !enabled ? "Desactivado" : !live ? "Sin vídeo USB" : labels[status]}
        </p>
        <div className="gesture-count">
          Peinetas <output aria-label="Peinetas contadas">{total ?? 0}</output>
          <button type="button" disabled={!total} onClick={() => setTotal(0)}>Poner a cero</button>
        </div>
    </section>
  );
}
