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
    const focus = () => { if (!controller.signal.aborted) void refresh(controller.signal); };
    window.addEventListener("focus", focus);
    return () => { controller.abort(); window.removeEventListener("focus", focus); };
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
    : status.enabled && status.running && status.effective !== status.mode
      ? "Modo guardado pendiente · activo " + (status.effective ?? "sin confirmar")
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
            {status?.enabled && (!status.running || status.effective !== status.mode) &&
              <button className="btn" disabled={busy} onClick={() => void update({mode:status.mode})}>Reintentar aplicación</button>}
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
                <strong>{mode === "live" ? <>GPT-Live 1.1 <small className="voice-legacy">Legacy</small></> : "Clásico"}</strong>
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
      {status && <>
        <div className="settings-row row">
          <div className="audio-title">
            <span className="tile-icon"><Mic size={18} aria-hidden="true" /></span>
            <div>
              <h3 id="wake-title">Activar al decir «Lux»</h3>
              <p id="wake-help">{!status.running || status.mode !== "classic"
                ? "Disponible con la conversación clásica encendida."
                : status.wake === "off" ? "Solo con el botón de hablar."
                : status.wake === "test" ? "Cuenta las detecciones en Conversación sin responder."
                : "Escucha local incluso al cerrar la web. El botón sigue disponible."}</p>
            </div>
          </div>
          <button type="button" className="settings-switch" role="switch" aria-checked={status.wake === "on"}
            aria-labelledby="wake-title" aria-describedby="wake-help" disabled={busy}
            onClick={() => void update({ wake: status.wake === "on" ? "off" : "on" })}>
            <span aria-hidden="true" />
          </button>
        </div>
        <fieldset className="voice-mode" disabled={busy || status.mode !== "classic"}>
          <legend className="eyebrow">Al decir «Lux»</legend>
          <label>
            <Mic size={20} aria-hidden="true" />
            <span><strong>Una respuesta</strong><span>Di «Lux» para cada petición.</span></span>
            <input type="radio" name="follow" checked={!status.follow}
              onChange={() => void update({ follow: 0 })} />
          </label>
          <label>
            <Speech size={20} aria-hidden="true" />
            <span><strong>Conversación</strong><span>Continúa después de cada respuesta. Di «hasta luego» o guarda silencio para terminar.</span></span>
            <input type="radio" name="follow" checked={status.follow > 0}
              onChange={() => void update({ follow: 15 })} />
          </label>
          <div className="settings-row row">
            <span id="speech-pause-label">Pausa al hablar</span>
            <select aria-labelledby="speech-pause-label" className="btn" value={status.pauseMs}
              onChange={event => void update({ pauseMs: Number(event.target.value) })}>
              {[1000, 2000, 3000, 4000, 5000].map(ms =>
                <option key={ms} value={ms}>{(ms / 1000).toLocaleString("es-ES")} s</option>)}
            </select>
          </div>
          {status.follow > 0 && <div className="settings-row row">
            <span>Terminar tras un silencio de</span>
            <select className="btn" aria-label="Duración del silencio" value={status.follow}
              onChange={event => void update({ follow: Number(event.target.value) })}>
              {[5, 10, 15, 20, 30, 45, 60].map(seconds =>
                <option key={seconds} value={seconds}>{seconds} s</option>)}
            </select>
          </div>}
        </fieldset>
        <button type="button" className="btn" disabled={busy || status.mode !== "classic" || !status.running}
          onClick={() => void update({ wake: status.wake === "test" ? "off" : "test" })}>
          {status.wake === "test" ? "Terminar prueba y apagar escucha" : "Probar detección en silencio"}
        </button>
      </>}
      {error && <p role="alert" className="settings-error">{error}</p>}
    </section>
  );
}
