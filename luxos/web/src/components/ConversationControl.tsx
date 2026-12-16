import { useCallback, useEffect, useState } from "react";
import { AudioLines, Mic, Speech } from "lucide-react";

import type { ConversationChange, ConversationStatus } from "../lib/conversation";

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
      setError(failure instanceof Error && failure.message.startsWith("El servicio") ? failure.message : "No se pudo aplicar el ajuste de conversación.");
      await refresh();
    }
  }

  const stateLabel = busy ? status ? "Aplicando…" : "Comprobando…"
    : !status ? "Estado no disponible"
    : status.running === status.enabled ? status.enabled ? "Activada" : "Desactivada"
    : status.enabled ? "Activada en configuración · servicio detenido" : "Desactivada en configuración · servicio aún activo";

  return (
    <section className="panel preferences" aria-labelledby="conversation-title">
      <div className="settings-row row">
        <div className="audio-title">
          <span className="tile-icon"><Speech size={18} aria-hidden="true" /></span>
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
          <button type="button" className="btn" onClick={() => { setError(""); setBusy(true); void refresh(); }}>
            Reintentar
          </button>
        )}
      </div>
      {status && (
        <fieldset className="voice-mode" disabled={busy}>
          <legend className="eyebrow">Modo de voz</legend>
          {(["classic", "live"] as const).map(mode => {
            const Icon = mode === "live" ? AudioLines : Mic;
            return <label key={mode}>
              <Icon size={20} aria-hidden="true" />
              <span>
                <strong>{mode === "live" ? "GPT-Live 1.1" : "Clásico"}</strong>
                <span>{mode === "live"
                  ? "Pulsa una vez para abrir la conversación en directo y otra para terminarla."
                  : "Mantén pulsado para hablar y suelta para enviar. También puedes dejar la grabación abierta."}</span>
              </span>
              <input type="radio" name="voice-mode" value={mode} checked={mode === status.mode}
                onChange={() => void update({ mode })} />
            </label>;
          })}
        </fieldset>
      )}
      {error && <p role="alert" className="settings-error">{error}</p>}
    </section>
  );
}
