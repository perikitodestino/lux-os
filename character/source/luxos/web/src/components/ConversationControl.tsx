import { useCallback, useEffect, useState } from "react";
import { Speech } from "lucide-react";

import type { ConversationChange, ConversationMode, ConversationStatus } from "../lib/conversation";

const endpoint = "/api/settings/conversation";

export default function ConversationControl() {
  const [status, setStatus] = useState<ConversationStatus | null>(null);
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState("");

  const refresh = useCallback(async (signal?: AbortSignal) => {
    try {
      const response = await fetch(endpoint, { cache: "no-store", signal });
      if (!response.ok) throw new Error();
      setStatus(await response.json());
    } catch {
      if (!signal?.aborted) setStatus(null);
    } finally {
      if (!signal?.aborted) setBusy(false);
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    void refresh(controller.signal);
    return () => controller.abort();
  }, [refresh]);

  async function update(change: ConversationChange) {
    setBusy(true);
    setError("");
    try {
      const response = await fetch(endpoint, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(change),
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.error);
      setStatus(result);
      setBusy(false);
    } catch (failure) {
      setError(failure instanceof Error && failure.message ? failure.message : "No se pudo aplicar el ajuste.");
      await refresh();
    }
  }

  const stateLabel = busy ? status ? "Aplicando…" : "Comprobando…"
    : !status ? "Estado no disponible"
    : status.running === status.enabled ? status.enabled ? "Activada" : "Desactivada"
    : status.enabled ? "Activada en configuración · servicio detenido" : "Desactivada en configuración · servicio aún activo";

  return (
    <section className="camera-option audio-panel" aria-labelledby="conversation-title">
      <div className="settings-row">
        <div className="audio-title">
          <span className="card-icon"><Speech size={28} aria-hidden="true" /></span>
          <div>
            <h2 id="conversation-title">Conversación</h2>
            <p id="conversation-state" role="status">{stateLabel}</p>
          </div>
        </div>
        {status ? (
          <button type="button" className="settings-switch" role="switch" aria-checked={status.enabled}
            aria-labelledby="conversation-title" aria-describedby="conversation-state" disabled={busy}
            onClick={() => void update({ enabled: !status.enabled })}>
            <span aria-hidden="true" />
          </button>
        ) : !busy && (
          <button type="button" className="camera-button" onClick={() => { setError(""); setBusy(true); void refresh(); }}>
            Reintentar
          </button>
        )}
      </div>
      {status && (
        <div className="voice-mode">
          <label htmlFor="voice-mode">Modo de voz</label>
          <select id="voice-mode" value={status.mode} disabled={busy}
            onChange={(event) => void update({ mode: event.currentTarget.value as ConversationMode })}>
            <option value="classic">Pulsación mantenida</option>
            <option value="live">GPT-Live 1.1</option>
          </select>
          <p>{status.mode === "live" ? "Pulsa una vez para hablar y otra para cerrar la conversación." : "Mantén pulsado para hablar y suelta para oír la respuesta."}</p>
        </div>
      )}
      {error && <p role="alert" className="settings-error">{error}</p>}
    </section>
  );
}
