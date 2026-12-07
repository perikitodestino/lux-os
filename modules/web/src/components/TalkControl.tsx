import { useCallback, useEffect, useRef, useState } from "react";
import { Mic, Square } from "lucide-react";

import type { VoiceAction, VoiceStatus } from "../lib/conversation";

const endpoint = "/api/conversation";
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
  const client = useRef("");
  const queue = useRef(Promise.resolve());
  const current = useRef<VoiceStatus | null>(null);
  const holding = useRef(false);
  const liveRequested = useRef(false);
  const active = useRef(false);

  const command = useCallback((action: VoiceAction) => {
    queue.current = queue.current.then(async () => {
      if (!active.current) return;
      try {
        const next = await send(action, client.current);
        if (!active.current) {
          if (next.owned) await send("cancel", client.current, true).catch(() => undefined);
          return;
        }
        current.current = next;
        setStatus(next);
        if (action === "start" && !next.owned) liveRequested.current = false;
        if (action === "start" || action === "finish" || action === "cancel") setError(next.error ?? "");
      } catch (failure) {
        if (!active.current) return;
        if (action === "start") liveRequested.current = false;
        if (action === "status" || action === "keep") {
          current.current = null;
          setStatus(null);
        } else {
          setError(failure instanceof Error ? failure.message : "Error de comunicación.");
        }
      } finally {
        if (active.current && (action === "start" || action === "finish")) setLivePending(false);
      }
    });
    return queue.current;
  }, []);

  useEffect(() => {
    if (!client.current) {
      client.current = Array.from(crypto.getRandomValues(new Uint8Array(16)), (byte) => byte.toString(16).padStart(2, "0")).join("");
    }
    active.current = true;
    let disposed = false;
    let timer: ReturnType<typeof setTimeout>;

    async function refresh() {
      const state = current.current;
      await command(state?.owned && (holding.current || liveRequested.current) ? "keep" : "status");
      if (!disposed) timer = setTimeout(refresh, state?.state === "off" || state?.state === "unavailable" ? 1600 : 350);
    }

    function cancelHold() {
      if (!holding.current) return;
      holding.current = false;
      void command("cancel");
    }

    function releasePage() {
      holding.current = false;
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
  }, [command]);

  const live = status?.mode === "live";
  const idle = status?.state === "idle";
  const canEnd = status?.owned && (status.state === "starting" || status.state === "listening");
  const capturing = status?.state === "recording" || status?.state === "listening";

  function startHold() {
    if (!idle || holding.current || live) return;
    holding.current = true;
    setError("");
    void command("start");
  }

  function endHold(action: "finish" | "cancel") {
    if (!holding.current) return;
    holding.current = false;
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
        {status ? labels[status.state] : "Conectando con Lux…"}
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
        <button type="button" className="camera-button talk-button" aria-disabled={!idle && !status.owned}
          aria-pressed={status.owned && capturing} onPointerDown={(event) => {
            if (event.button !== 0 || !idle) return;
            event.currentTarget.setPointerCapture(event.pointerId);
            startHold();
          }}
          onPointerUp={() => endHold("finish")}
          onPointerCancel={() => endHold("cancel")}
          onLostPointerCapture={() => endHold("cancel")}
          onKeyDown={(event) => {
            if (event.key !== " " && event.key !== "Enter") return;
            event.preventDefault();
            if (!event.repeat) startHold();
          }}
          onKeyUp={(event) => {
            if (event.key !== " " && event.key !== "Enter") return;
            event.preventDefault();
            endHold("finish");
          }}
          onBlur={() => endHold("cancel")}>
          <Mic size={18} aria-hidden="true" />
          Mantén pulsado para hablar
        </button>
      )}
      {(error || status?.error) && <p className="settings-error" role="alert">{error || status?.error}</p>}
    </section>
  );
}
