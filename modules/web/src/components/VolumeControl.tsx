import { useCallback, useEffect, useState } from "react";
import { Volume2, VolumeX } from "lucide-react";

type Output = { volume: number; muted: boolean };
type Change = { volume: number } | { muted: boolean };
const endpoint = "/api/audio/volume";

export default function VolumeControl() {
  const [output, setOutput] = useState<Output | null>(null);
  const [draft, setDraft] = useState(0);
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState("");

  const request = useCallback(async (change?: Change, signal?: AbortSignal) => {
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
      setDraft(Math.min(state.volume, 100));
    } catch {
      if (!signal?.aborted) {
        setOutput(null);
        setError("No se pudo acceder a la salida de audio. Comprueba el adaptador USB de Lux.");
      }
    } finally {
      if (!signal?.aborted) setBusy(false);
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    void request(undefined, controller.signal);
    return () => controller.abort();
  }, [request]);

  useEffect(() => {
    if (busy || !output || draft === Math.min(output.volume, 100)) return;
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
            disabled={busy}
            onChange={(event) => setDraft(event.currentTarget.valueAsNumber)}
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
    </section>
  );
}
