import { useCallback, useEffect, useRef, useState } from "react";
import { ArrowUp, Lock, Mic, Send, Square } from "lucide-react";

import type { VoiceAction, VoiceStatus } from "../lib/conversation";

const endpoint = "/api/conversation";
const lockDistance = 56;
type ClassicInput = "held" | "locked";
const labels: Record<VoiceStatus["state"], string> = {
  off: "Conversación desactivada",
  unavailable: "Servicio de voz no disponible",
  idle: "Listo para hablar",
  starting: "Abriendo el micrófono…",
  recording: "Grabando",
  processing: "Procesando el turno…",
  listening: "Sesión abierta",
  closing: "Cerrando la sesión…",
  error: "Error de audio",
};

async function send(action: VoiceAction, client: string, keepalive = false): Promise<VoiceStatus> {
  const response = await fetch(action === "status" ? `${endpoint}?client=${client}` : endpoint, {
    cache: "no-store",
    signal: AbortSignal.timeout(6000),
    ...(action === "status" ? {} : {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action, client }),
      keepalive,
    }),
  });
  if (!response.ok) throw new Error("No se pudo contactar con el servicio de voz.");
  return response.json();
}

export default function TalkControl() {
  const [status, setStatus] = useState<VoiceStatus | null>(null);
  const [error, setError] = useState("");
  const [livePending, setLivePending] = useState(false);
  const [locked, setLocked] = useState(false);
  const client = useRef("");
  const queue = useRef(Promise.resolve());
  const current = useRef<VoiceStatus | null>(null);
  const classicInput = useRef<ClassicInput | null>(null);
  const pointer = useRef<{ id: number; startY: number } | null>(null);
  const liveRequested = useRef(false);
  const active = useRef(false);

  const clearClassic = useCallback(() => {
    classicInput.current = null;
    pointer.current = null;
    setLocked(false);
  }, []);

  const command = useCallback((action: VoiceAction) => {
    queue.current = queue.current.then(async () => {
      if (!active.current) return;
      try {
        const next = await send(action, client.current);
        if (!active.current) {
          if (next.owned) await send("cancel", client.current, true).catch(() => undefined);
          return;
        }
        if (classicInput.current && !next.owned && (action === "start" || current.current?.owned)) {
          clearClassic();
        }
        current.current = next;
        setStatus(next);
        if (action === "start" && !next.owned) liveRequested.current = false;
        if (action === "start" || action === "finish" || action === "cancel") setError(next.error ?? "");
      } catch (failure) {
        if (!active.current) return;
        if (action === "start") {
          liveRequested.current = false;
          clearClassic();
        }
        if (action === "status" || action === "keep") {
          setStatus(null);
        } else {
          setError(failure instanceof Error ? failure.message : "Error de comunicación.");
        }
      } finally {
        if (active.current && (action === "start" || action === "finish")) setLivePending(false);
      }
    });
    return queue.current;
  }, [clearClassic]);

  useEffect(() => {
    if (!client.current) {
      client.current = Array.from(crypto.getRandomValues(new Uint8Array(16)), (byte) => byte.toString(16).padStart(2, "0")).join("");
    }
    active.current = true;
    let disposed = false;
    let timer: ReturnType<typeof setTimeout>;

    async function refresh() {
      const state = current.current;
      await command(state?.owned && (classicInput.current || liveRequested.current) ? "keep" : "status");
      if (!disposed) timer = setTimeout(refresh, state?.state === "off" || state?.state === "unavailable" ? 1600 : 350);
    }

    function cancelHold() {
      if (classicInput.current !== "held") return;
      clearClassic();
      void command("cancel");
    }

    function releasePage() {
      clearClassic();
      liveRequested.current = false;
      void send("cancel", client.current, true).catch(() => undefined);
    }

    void refresh();
    window.addEventListener("blur", cancelHold);
    window.addEventListener("pagehide", releasePage);
    return () => {
      disposed = true;
      active.current = false;
      clearTimeout(timer);
      releasePage();
      window.removeEventListener("blur", cancelHold);
      window.removeEventListener("pagehide", releasePage);
    };
  }, [clearClassic, command]);

  const live = status?.mode === "live";
  const idle = status?.state === "idle";
  const canEnd = status?.owned && (status.state === "starting" || status.state === "listening");
  const capturing = status?.state === "recording" || status?.state === "listening";

  function startClassic(input: ClassicInput) {
    if (!idle || classicInput.current || live) return false;
    classicInput.current = input;
    setLocked(input === "locked");
    setError("");
    void command("start");
    return true;
  }

  function endClassic(action: "finish" | "cancel", input: ClassicInput) {
    if (classicInput.current !== input) return;
    clearClassic();
    void command(action);
  }

  function toggleLive() {
    if (livePending || (!idle && !canEnd)) return;
    setError("");
    setLivePending(true);
    liveRequested.current = !canEnd;
    void command(canEnd ? "finish" : "start");
  }

  return (
    <section className="camera-option audio-panel talk-panel" aria-label="Control de voz">
      {status?.mode && <h2>{live ? "GPT-Live 1.1" : "Pulsación mantenida"}</h2>}
      <p className="talk-status" role="status" data-capturing={capturing}>
        <span className="status-dot" aria-hidden="true" />
        {locked && status?.owned && status.state === "recording"
          ? "Grabando sin mantener pulsado"
          : status ? labels[status.state] : "Conectando con Lux…"}
      </p>
      {status?.state === "off" ? (
        <a className="back-link" href="/settings/">Activar conversación en Configuración</a>
      ) : live ? (
        <button type="button" className="camera-button talk-button" disabled={livePending || (!idle && !canEnd)}
          onClick={toggleLive}>
          {canEnd ? <Square size={18} aria-hidden="true" /> : <Mic size={18} aria-hidden="true" />}
          {canEnd ? "Terminar conversación" : "Iniciar conversación"}
        </button>
      ) : status?.mode === "classic" && (
        locked ? (
          <div className="talk-actions">
            <button type="button" className="camera-button talk-button"
              disabled={!status.owned || status.state !== "recording"}
              onClick={() => endClassic("finish", "locked")}>
              <Send size={18} aria-hidden="true" />
              Enviar grabación
            </button>
            <button type="button" className="camera-button talk-button"
              onClick={() => endClassic("cancel", "locked")}>
              Cancelar
            </button>
          </div>
        ) : (
          <>
            <div className="talk-actions">
              <button type="button" className="camera-button talk-button" aria-disabled={!idle && !status.owned}
                aria-pressed={status.owned && capturing} onPointerDown={(event) => {
                  if (event.button !== 0 || !startClassic("held")) return;
                  pointer.current = { id: event.pointerId, startY: event.clientY };
                  event.currentTarget.setPointerCapture(event.pointerId);
                }}
                onPointerMove={(event) => {
                  const press = pointer.current;
                  if (press?.id !== event.pointerId || press.startY - event.clientY < lockDistance) return;
                  classicInput.current = "locked";
                  pointer.current = null;
                  setLocked(true);
                }}
                onPointerUp={(event) => {
                  if (pointer.current?.id === event.pointerId) endClassic("finish", "held");
                }}
                onPointerCancel={(event) => {
                  if (pointer.current?.id === event.pointerId) endClassic("cancel", "held");
                }}
                onLostPointerCapture={(event) => {
                  if (pointer.current?.id === event.pointerId) endClassic("cancel", "held");
                }}
                onKeyDown={(event) => {
                  if (event.key !== " " && event.key !== "Enter") return;
                  event.preventDefault();
                  if (!event.repeat) startClassic("held");
                }}
                onKeyUp={(event) => {
                  if (event.key !== " " && event.key !== "Enter") return;
                  event.preventDefault();
                  if (!pointer.current) endClassic("finish", "held");
                }}
                onBlur={() => endClassic("cancel", "held")}>
                <Mic size={18} aria-hidden="true" />
                Mantén pulsado para hablar
              </button>
              <button type="button" className="camera-button talk-button" disabled={!idle}
                onClick={() => startClassic("locked")}>
                <Lock size={16} aria-hidden="true" />
                Grabar sin mantener
              </button>
            </div>
            <p className="talk-hint"><ArrowUp size={15} aria-hidden="true" /> Desliza hacia arriba al pulsar para dejar la grabación abierta.</p>
          </>
        )
      )}
      {(error || status?.error) && <p className="settings-error" role="alert">{error || status?.error}</p>}
    </section>
  );
}
