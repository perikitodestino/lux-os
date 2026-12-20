import { subscribeUpdates, suspended } from "../lib/updates";
import { useCallback, useEffect, useRef, useState } from "react";
import { ArrowUp, AudioLines, Lock, Mic, MicOff, Send, Settings2, Square } from "lucide-react";

import { useAudio, useSuspended } from "../lib/observe";
import { missingAudio } from "../lib/device";
import type { HardwareStatus } from "../lib/status";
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

function newClient() {
  return Array.from(crypto.getRandomValues(new Uint8Array(16)), b => b.toString(16).padStart(2, "0")).join("");
}

async function send(action: VoiceAction, client: string, expected: VoiceStatus | null, keepalive = false): Promise<VoiceStatus> {
  const response = await fetch(action === "status" ? `${endpoint}?client=${client}` : endpoint, {
    cache: "no-store",
    signal: AbortSignal.timeout(6000),
    ...(action === "status" ? {} : {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action, client, mode: expected?.mode, generation: expected?.generation }),
      keepalive,
    }),
  });
  if (!response.ok) throw new Error("No se pudo contactar con el servicio de voz.");
  return response.json();
}

const engines = {
  stt: [
    ["base", "Whisper Base", "Original · multilingüe"],
    ["q8", "Whisper Base Q8", "Compacto · multilingüe"],
    ["hitz8", "HiTZ Q8", "Ajustado al español"],
    ["fast", "Faster Whisper", "Base INT8 · en memoria"],
  ],
  voice: [], notice: [],
};

const voiceFamilies = [
  { id: "mini", label: "Kitten" },
  { id: "kokoro", label: "Kokoro" },
] as const;

function voiceFamily(key: string) {
  return voiceFamilies.find(family => key.startsWith(family.id + "/"));
}

function SpeechChoice({kind}: {kind: keyof typeof engines}) {
  const [value, setValue] = useState("");
  const [pendingFamily, setPendingFamily] = useState<(typeof voiceFamilies)[number]["id"]>();
  const [available, setAvailable] = useState<string[]>([]);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");
  const title = kind === "stt" ? "Reconocimiento de voz" : kind === "notice" ? "Avisos locales" : "Voz de Lux";
  const Icon = kind === "stt" ? Mic : AudioLines;
  const [options,setOptions] = useState<string[][]>(engines[kind]);
  const grouped = kind === "voice";
  const family = grouped ? pendingFamily ?? voiceFamily(value)?.id : undefined;
  const familyOptions = family ? options.filter(([key]) => voiceFamily(key)?.id === family) : [];
  const mainValue = family ? "family:" + family : value;

  async function load(next?: string) {
    setSaving(true);
    try {
      const response = await fetch("/api/settings/" + (kind === "notice" ? "voice" : kind), next ? {
        method: "PATCH", headers: {"Content-Type":"application/json"}, body: JSON.stringify({[kind]:next})
      } : {cache:"no-store"});
      if (!response.ok) throw Error();
      const data = await response.json();
      if (kind !== "stt") {
        const choices: Record<string,[string,string]> = kind === "voice" ? data.voices : data.notices;
        setOptions(Object.entries(choices).map(([key,[engine,name]]) => [key, engine+" · "+name,
          kind === "notice" ? "Invocación, despedida y GPT-Live" :
          engine === "Pocket TTS" ? "Síntesis lenta en la Pi 5" : "Síntesis local en español"]));
      }
      setAvailable(data.models ?? options.map(([key]) => key));
      setValue(data[kind]);
      if (next) setPendingFamily(undefined);
      setMessage(next ? kind !== "stt" ? "Guardado para la próxima síntesis" : "Guardado para el próximo turno" : "");
    } catch { setMessage(next ? "No se pudo guardar" : "No se pudo consultar"); }
    finally { setSaving(false); }
  }
  useEffect(() => {
    void load();
    const update = () => {
      if (!document.querySelector("#classic-" + kind + ":disabled")) void load();
    };
    window.addEventListener("focus", update);
    return () => window.removeEventListener("focus", update);
  }, [kind]);
  return <div className="speech-field">
    <label htmlFor={"classic-" + kind}><Icon size={15} aria-hidden="true"/>{title}</label>
    <select id={"classic-" + kind} disabled={saving || !value} value={mainValue}
      onChange={event => {
        const next = event.target.value;
        const group = voiceFamilies.find(item => next === "family:" + item.id);
        if (group) {
          setPendingFamily(group.id);
          setMessage("");
        } else {
          void load(next);
        }
      }}>
      {!value && <option value="">{saving ? "Consultando…" : "Sin conexión"}</option>}
      {options.map(([key, name]) => {
        const group = grouped ? voiceFamily(key) : undefined;
        if (!group) {
          return <option key={key} value={key} disabled={!available.includes(key)}>{name}</option>;
        }
        const first = options.find(([candidate]) => voiceFamily(candidate)?.id === group.id)?.[0];
        if (first !== key) return null;
        const enabled = options.some(([candidate]) =>
          voiceFamily(candidate)?.id === group.id && available.includes(candidate));
        return <option key={group.id} value={"family:" + group.id} disabled={!enabled}>{group.label} ›</option>;
      })}
    </select>
    {family && <select aria-label={"Voz de " + voiceFamilies.find(item => item.id === family)?.label}
      disabled={saving} value={voiceFamily(value)?.id === family ? value : ""}
      onChange={event => void load(event.target.value)}>
      <option value="" disabled>Elige una voz</option>
      {familyOptions.map(([key, name]) =>
        <option key={key} value={key} disabled={!available.includes(key)}>{name.split(" · ").at(-1)}</option>)}
    </select>}
    <small role="status">{message || (pendingFamily && pendingFamily !== voiceFamily(value)?.id
      ? "Elige una voz para guardar el cambio"
      : value && !available.includes(value) ? "Modelo no disponible" : options.find(([key]) => key === value)?.[2])}</small>
  </div>;
}

function ClassicVoice() {
  return <div className="speech-fields"><SpeechChoice kind="stt"/><SpeechChoice kind="voice"/><SpeechChoice kind="notice"/></div>;
}

export default function TalkControl({ initial }: { initial: HardwareStatus }) {
  const hardware = useAudio(initial);
  const paused = useSuspended();
  const blocked = missingAudio(hardware);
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
    const expected = current.current;
    const owner = client.current;
    queue.current = queue.current.then(async () => {
      if (!active.current) return;
      try {
        const next = await send(action, owner, expected);
        if (owner !== client.current) return;
        if (!active.current) {
          if (next.owned) await send("cancel", owner, next, true).catch(() => undefined);
          return;
        }
        if (action === "status" && suspended() && !classicInput.current && !liveRequested.current) return;
        if (next.state === "unavailable" && current.current?.owned) {
          setStatus(null);
          return;
        }
        if (classicInput.current && !next.owned && (action === "start" || current.current?.owned)) {
          clearClassic();
          if (action !== "start") setError("La grabación caducó o se interrumpió. No se ha enviado.");
        }
        if (next.owned && next.mode === "classic" && classicInput.current === "locked") setLocked(true);
        current.current = next;
        setStatus(next);
        if (action === "start" && !next.owned) liveRequested.current = false;
        if (action === "start" || action === "finish" || action === "cancel") setError(next.error ?? "");
      } catch (failure) {
        if (!active.current) return;
        if (action === "start") {
          try {
            const recovered = await send("status", owner, null);
            if (active.current && recovered.owned && recovered.generation === expected?.generation) {
              current.current = recovered;
              setStatus(recovered);
              return;
            }
          } catch { /* The lease will close a disconnected session. */ }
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

    // Keep ownership of an active turn even when visual updates are paused.
    let reading = false;
    async function refresh() {
      if (reading || disposed) return;
      clearTimeout(timer);
      const state = current.current;
      const keep = state?.owned && (classicInput.current || liveRequested.current);
      if (suspended() && !classicInput.current && !liveRequested.current) return;
      reading = true;
      await command(keep ? "keep" : "status");
      reading = false;
      if (!disposed) timer = setTimeout(refresh, state?.state === "off" || state?.state === "unavailable" ? 1600 : 350);
    }

    function cancelHold() {
      if (classicInput.current !== "held") return;
      clearClassic();
      void command("cancel");
    }

    function releasePage() {
      if (!current.current?.owned && !classicInput.current && !liveRequested.current) return;
      clearClassic();
      liveRequested.current = false;
      void send("cancel", client.current, current.current, true).catch(() => undefined);
    }

    const unsubscribe = subscribeUpdates(refresh);
    void refresh();
    window.addEventListener("blur", cancelHold);
    window.addEventListener("pagehide", releasePage);
    return () => {
      disposed = true;
      unsubscribe();
      active.current = false;
      clearTimeout(timer);
      releasePage();
      window.removeEventListener("blur", cancelHold);
      window.removeEventListener("pagehide", releasePage);
    };
  }, [clearClassic, command]);

  const live = status?.mode === "live";
  const idle = status?.state === "idle" && !blocked && !paused;
  const canEnd = status?.owned && (status.state === "starting" || status.state === "listening");
  const capturing = status?.state === "recording" || status?.state === "listening";

  function startClassic(input: ClassicInput) {
    if (!idle || classicInput.current || live) return false;
    client.current = newClient();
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
    if (!canEnd) client.current = newClient();
    liveRequested.current = !canEnd;
    void command(canEnd ? "finish" : "start");
  }

  const wakeLabels: Record<string, string> = {
    continuing: "Puedes seguir hablando sin decir Lux", loading: "Preparando el detector", waiting: "Esperando «Lux»", listening: "Escuchando tu petición",
    paused: "Detección en pausa", prompt: "Dime…", matched: "¡Lux detectado!",
    error: "Detector no disponible. Reintentando…",
  };
  const unavailable = !status || status.state === "off" || status.state === "unavailable";
  const missing = blocked && status?.state === "idle";
  const Icon = capturing ? AudioLines : unavailable || missing ? MicOff : Mic;
  return (
    <section className="panel talk-panel" aria-label="Control de voz">
      <div className="panel-head">
        <h2 className="eyebrow">{status?.mode ? live ? <>GPT-Live 1.1 <small className="voice-legacy">Legacy</small></> : "Modo clásico" : "Control de voz"}</h2>
        <a className="link" href="/settings/"><Settings2 size={16} />Configurar</a>
      </div>
      <div className="talk-body">
      <div className="talk-symbol" data-on={capturing} data-off={unavailable || missing}>
        <Icon size={34} aria-hidden="true" />
      </div>
      <p className="talk-status" role="status" data-capturing={capturing}>
        {paused && !status?.owned ? "Reanuda los datos para consultar la voz" : missing ? "Falta un dispositivo de audio" : locked && status?.owned && status.state === "recording"
          ? "Grabando sin mantener pulsado"
          : status?.wakeState === "listening" && status.state === "processing" ? "Escuchando tu petición"
          : status ? labels[status.state] : "Conectando con Lux…"}
      </p>
      {!paused && status?.wakeState && wakeLabels[status.wakeState] && (
        <p className="eyebrow">{wakeLabels[status.wakeState]} · {status.detections} detecciones
          {status.wakeStats ? ` · Prueba silenciosa · ${status.wakeStats.speech} intervenciones de voz` : ""}</p>
      )}
      {status?.state === "off" ? (
        <a className="btn" href="/settings/">Ir a Configuración</a>
      ) : missing ? (
        <a className="btn" href="/audio/">Ver micrófono y altavoces</a>
      ) : live ? (
        <button type="button" className="btn primary talk-button" disabled={livePending || (!idle && !canEnd)}
          onClick={toggleLive}>
          {canEnd ? <Square size={18} aria-hidden="true" /> : <Mic size={18} aria-hidden="true" />}
          {canEnd ? "Terminar conversación" : "Iniciar conversación"}
        </button>
      ) : status?.mode === "classic" && (
        locked ? (
          <div className="talk-actions">
            <button type="button" className="btn primary talk-button"
              disabled={!status.owned || status.state !== "recording"}
              onClick={() => endClassic("finish", "locked")}>
              <Send size={18} aria-hidden="true" />
              Enviar grabación
            </button>
            <button type="button" className="btn talk-button"
              onClick={() => endClassic("cancel", "locked")}>
              Cancelar
            </button>
          </div>
        ) : (
          <>
            <div className="talk-actions">
              <button type="button" className="btn primary talk-button hold" aria-disabled={!idle && !status.owned}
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
              <button type="button" className="btn talk-button" disabled={!idle}
                onClick={() => startClassic("locked")}>
                <Lock size={16} aria-hidden="true" />
                Grabar sin mantener
              </button>
            </div>
            <p className="talk-hint"><ArrowUp size={15} aria-hidden="true" /> Desliza hacia arriba al pulsar para dejar la grabación abierta.</p>
          </>
        )
      )}
      </div>
      {status?.mode === "classic" ? <ClassicVoice /> : live && <SpeechChoice kind="notice"/>}
      {(error || status?.error) && <p className="settings-error" role="alert">{error || status?.error}</p>}
    </section>
  );
}
