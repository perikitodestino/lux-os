import { useSuspended } from "../lib/observe";
import { pollUpdates } from "../lib/updates";
import { useCallback, useEffect, useRef, useState } from "react";
import { Play, Square, Volume2, VolumeX } from "lucide-react";

type Output = { volume: number; muted: boolean; testing: boolean; testFailed: boolean };
type Change = { test: boolean } | { volume: number } | { muted: boolean };
const endpoint = "/api/audio/volume";

export default function VolumeControl({ compact = false, showTest = true }: { compact?: boolean; showTest?: boolean }) {
  const paused = useSuspended();
  const [output, setOutput] = useState<Output | null>(null);
  const [draft, setDraft] = useState(0);
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState("");
  const pending = useRef(false);
  const editing = useRef(false);
  const dragPointer = useRef<number | null>(null);
  const revision = useRef(0);

  const request = useCallback(async (change?: Change, signal?: AbortSignal) => {
    const version = ++revision.current;
    pending.current = true;
    setBusy(true);
    setError("");
    try {
      const response = await fetch(endpoint, change ? {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(change),
      } : { cache: "no-store", signal });
      if (!response.ok) throw new Error();
      const state: Output = await response.json();
      setOutput(state);
      if (version === revision.current) {
        editing.current = false;
        if (dragPointer.current === null) setDraft(Math.min(state.volume, 100));
      }
    } catch {
      if (!signal?.aborted) {
        if (version === revision.current) editing.current = false;
        if (!change) setOutput(null);
        setError(change ? "No se pudo aplicar el ajuste de audio."
          : "No se pudo acceder a la salida de audio. Comprueba el adaptador USB de Lux.");
      }
    } finally {
      if (!signal?.aborted) {
        pending.current = false;
        setBusy(false);
      }
    }
  }, []);

  useEffect(() => {
    async function refresh(signal: AbortSignal) {
      const version = revision.current;
      try {
        if (pending.current || editing.current || dragPointer.current !== null) return;
        const response = await fetch(endpoint, { cache: "no-store", signal: AbortSignal.any([signal, AbortSignal.timeout(5000)]) });
        if (!response.ok) throw new Error();
        const state: Output = await response.json();
        if (signal.aborted || version !== revision.current) return;
        setOutput(state);
        setDraft(Math.min(state.volume, 100));
        setError("");
      } catch {
        if (!signal.aborted && version === revision.current && !editing.current && dragPointer.current === null) {
          setOutput(null);
          setError("Se ha perdido la conexión con la salida de audio.");
        }
      } finally {
        if (!signal.aborted && version === revision.current) setBusy(false);
      }
    }

    function releasePointer(event: PointerEvent) {
      if (event.pointerId === dragPointer.current) dragPointer.current = null;
    }

    function releaseOnBlur() {
      dragPointer.current = null;
    }

    window.addEventListener("pointerup", releasePointer);
    window.addEventListener("pointercancel", releasePointer);
    window.addEventListener("blur", releaseOnBlur);
    const stop = pollUpdates(refresh, compact ? 3000 : 800);
    return () => {
      stop();
      window.removeEventListener("pointerup", releasePointer);
      window.removeEventListener("pointercancel", releasePointer);
      window.removeEventListener("blur", releaseOnBlur);
    };
  }, [compact]);

  useEffect(() => {
    if (busy || !output || !editing.current) return;
    if (draft === Math.min(output.volume, 100)) {
      editing.current = false;
      return;
    }
    const timer = setTimeout(() => void request({ volume: draft }), 250);
    return () => clearTimeout(timer);
  }, [busy, draft, output, request]);

  const Icon = output?.muted ? VolumeX : Volume2;
  if (compact) {
    return output ? <button className="btn mute-shortcut" type="button" disabled={busy || output.testing}
      aria-label={output.muted ? "Quitar silencio" : "Silenciar altavoces"} title={output.muted ? "Quitar silencio" : "Silenciar altavoces"}
      onClick={() => void request({ muted: !output.muted })}>
      <Icon size={15} />{error ? "Error" : output.muted ? "Silencio" : draft + " %"}
    </button> : <span className="muted">{paused ? "En pausa" : busy ? "Leyendo…" : "Sin control"}</span>;
  }
  return (
    <section className="panel volume-panel" aria-label="Salida de audio">
      <div className="audio-title">
        <span className="tile-icon"><Icon size={18} aria-hidden="true" /></span>
        <div><h2>Altavoces</h2><p>Tarjeta de sonido USB de Lux</p></div>
      </div>
      {output ? (
        <div className="audio-controls">
          <label htmlFor="speaker-volume">Volumen</label>
          <output data-muted={output.muted} htmlFor="speaker-volume">{draft === 100 && output.volume > 100 ? output.volume : draft} %</output>
          <input
            id="speaker-volume" disabled={output.testing}
            type="range"
            min="0"
            max="100"
            step="1"
            value={draft}
            onPointerDown={(event) => {
              if (!event.isPrimary || event.button !== 0) return;
              dragPointer.current = event.pointerId;
              revision.current++;
            }}
            onChange={(event) => {
              revision.current++;
              editing.current = true;
              setDraft(event.currentTarget.valueAsNumber);
            }}
          />
          <button type="button" className="btn" disabled={busy || output.testing || draft !== Math.min(output.volume, 100)}
            onClick={() => void request({ muted: !output.muted })}>
            <Icon size={16} />{output.muted ? "Quitar silencio" : "Silenciar"}
          </button>
        </div>
      ) : busy ? <p role="status">{paused ? "Lecturas en pausa" : "Comprobando la salida de audio…"}</p> : (
        <>
          <p className="warning" role="alert">{error}</p>
          <button type="button" className="btn" onClick={() => void request()}>Reintentar</button>
        </>
      )}
      {output && showTest && <>
        <button type="button" className="btn" disabled={busy && !output.testing}
          onClick={() => void request({ test: !output.testing })}>
          {output.testing ? <Square size={16} /> : <Play size={16} />}
          {output.testing ? "Parar prueba" : "Probar altavoces · 50 %"}
        </button>
        <p className="muted">Carefree · Kevin MacLeod · 3:25 · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></p>
        {output.testFailed && <p role="alert">Falló la prueba. Comprueba el archivo y la salida de audio.</p>}
      </>}
      {output && error && <p className="settings-error" role="alert">{error}</p>}
    </section>
  );
}
