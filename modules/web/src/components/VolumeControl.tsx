import { useCallback, useEffect, useRef, useState } from "react";
import { Volume2, VolumeX } from "lucide-react";

type Output = { volume: number; muted: boolean };
type Change = { volume: number } | { muted: boolean };
const endpoint = "/api/audio/volume";

export default function VolumeControl() {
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
    const controller = new AbortController();
    let timer: ReturnType<typeof setTimeout>;

    async function refresh() {
      const version = revision.current;
      try {
        if (pending.current || editing.current || dragPointer.current !== null || document.hidden) return;
        const response = await fetch(endpoint, { cache: "no-store", signal: controller.signal });
        if (!response.ok) return;
        const state: Output = await response.json();
        if (controller.signal.aborted || version !== revision.current) return;
        setOutput(state);
        setDraft(Math.min(state.volume, 100));
        setError("");
      } catch {
        // Keep the last reading until the output responds again.
      } finally {
        if (!controller.signal.aborted) timer = setTimeout(refresh, 800);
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
    void request(undefined, controller.signal);
    timer = setTimeout(refresh, 800);
    return () => {
      controller.abort();
      clearTimeout(timer);
      window.removeEventListener("pointerup", releasePointer);
      window.removeEventListener("pointercancel", releasePointer);
      window.removeEventListener("blur", releaseOnBlur);
    };
  }, [request]);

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
  return (
    <section className="camera-option audio-panel" aria-label="Salida de audio">
      <div className="audio-title">
        <span className="card-icon"><Icon size={28} aria-hidden="true" /></span>
        <div><h2>Altavoces</h2><p>Tarjeta de sonido USB de Lux</p></div>
      </div>
      {output ? (
        <div className="audio-controls">
          <label htmlFor="speaker-volume">Volumen</label>
          <output htmlFor="speaker-volume">{draft === 100 && output.volume > 100 ? output.volume : draft}%</output>
          <input
            id="speaker-volume"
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
          <button type="button" className="camera-button" disabled={busy || draft !== Math.min(output.volume, 100)}
            onClick={() => void request({ muted: !output.muted })}>
            {output.muted ? "Quitar silencio" : "Silenciar"}
          </button>
        </div>
      ) : busy ? <p role="status">Comprobando la salida de audio…</p> : (
        <>
          <p role="alert">{error}</p>
          <button type="button" className="camera-button" onClick={() => void request()}>Reintentar</button>
        </>
      )}
      {output && error && <p className="settings-error" role="alert">{error}</p>}
    </section>
  );
}
