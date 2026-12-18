import { useState, useEffect, useRef } from "react";
import { Music, Play, Pause, Square, Upload } from "lucide-react";
import { pollUpdates } from "../lib/updates";
import type { status } from "../server/player";

const clock = (s: number) => Math.floor(s/60) + ":" + String(Math.floor(s%60)).padStart(2,"0");

export default function Player() {
  const [state,set] = useState<Awaited<ReturnType<typeof status>>>();
  const [file,select] = useState<File>();
  const [busy,lock] = useState(false);
  const [error,warn] = useState("");
  const input = useRef<HTMLInputElement>(null);
  const version = useRef(0);
  const session = useRef("");
  const leaving = useRef(false);

  useEffect(() => {
    // Random UUIDs also work on the panel's HTTP LAN address.
    const makeSession = () => Array.from(crypto.getRandomValues(new Uint8Array(18)),
      byte => byte.toString(16).padStart(2, "0")).join("");
    session.current = makeSession();
    leaving.current = false;
    const notify = (action: string) => fetch("/api/player?" + new URLSearchParams({
      action, session: session.current,
    }), {
      method: "POST", keepalive: true,
      headers: {"X-Lux-Player":"1", "Content-Type":"application/json"},
    }).catch(() => {});
    const leave = () => {
      if (leaving.current) return;
      leaving.current = true;
      void notify("stop");
    };
    const restore = (event: PageTransitionEvent) => {
      if (!event.persisted) return;
      session.current = makeSession();
      leaving.current = false;
      select(undefined);
      set(undefined);
      lock(false);
    };
    const timer = setInterval(() => { if (!leaving.current) void notify("keep"); }, 15_000);
    const swap = () => {
      const current = window.location.pathname.replace(/\/$/, "");
      if (current !== "/player") leave();
    };
    document.addEventListener("astro:after-swap", swap);
    window.addEventListener("pagehide", leave);
    window.addEventListener("pageshow", restore);
    return () => {
      leave();
      clearInterval(timer);
      document.removeEventListener("astro:after-swap", swap);
      window.removeEventListener("pagehide", leave);
      window.removeEventListener("pageshow", restore);
    };
  }, []);

  useEffect(() => pollUpdates(async signal => {
    const current = version.current;
    try {
      const response = await fetch("/api/player",{signal});
      const data = await response.json();
      if (current === version.current && !signal.aborted) set(data);
    } catch { if (!signal.aborted) warn("Sin conexión con Lux."); }
  }, 1000), []);

  async function send(action: string, track?: File) {
    if (track && track.size > 512*1024*1024) return warn("El archivo supera los 512 MiB.");
    version.current++;
    lock(true);
    warn("");
    try {
      const params = new URLSearchParams({action, session:session.current, name:track?.name ?? ""});
      const response = await fetch("/api/player?" + params, {
        method:"POST", headers:{"X-Lux-Player":"1","Content-Type":track?"audio/mpeg":"application/json"}, body:track,
      });
      if (!response.ok) return warn(response.status === 409 ? "Para primero la prueba de altavoces." : "Revisa el MP3 y la salida USB de Lux.");
      set(await response.json());
      if (track) select(undefined);
    } catch { warn("No se pudo completar el envío."); }
    finally { version.current++; lock(false); }
  }

  const playing = state?.playing && !state.paused;
  return <section className="panel volume-panel" style={{minWidth:0}}>
    <div className="audio-title">
      <span className="tile-icon"><Music size={19}/></span>
      <div style={{minWidth:0,overflowWrap:"anywhere"}}>
        <h2>{state?.name || "Sin pista"}</h2>
        <p>{playing ? "Reproduciendo" : state?.paused ? "En pausa" : "Reproductor de Lux"}</p>
      </div>
    </div>
    <div className="inset" style={{display:"grid",gap:16}}>
      <progress aria-label="Progreso" style={{width:"100%",accentColor:"var(--mint)",height:7}}
        value={state?.position || 0} max={state?.duration || 1}/>
      <div style={{display:"flex",gap:10,alignItems:"center",flexWrap:"wrap"}}>
        <button className="btn primary" disabled={!state?.name || busy} onClick={()=>send(playing?"pause":"play")}>
          {playing ? <Pause size={16}/> : <Play size={16}/>}
          {playing ? "Pausar" : state?.paused ? "Reanudar" : "Reproducir"}
        </button>
        <button className="btn" disabled={!state?.playing || busy} onClick={()=>send("stop")}><Square size={15}/>Parar</button>
        <span className="muted" style={{marginLeft:"auto",fontVariantNumeric:"tabular-nums"}}>{clock(state?.position || 0)} / {clock(state?.duration || 0)}</span>
      </div>
    </div>
    <input hidden ref={input} type="file" accept=".mp3,audio/mpeg" onChange={event=>{
      select(event.target.files?.[0]); event.target.value=""; warn("");
    }}/>
    <button className="btn" disabled={busy} onClick={()=>input.current?.click()}><Upload size={16}/>Elegir MP3</button>
    {file && <><p style={{overflowWrap:"anywhere"}}>{file.name}</p>
      <button className="btn primary" disabled={busy || state?.uploading} onClick={()=>send("upload",file)}>
        {busy || state?.uploading ? "Enviando…" : "Enviar y reproducir"}
      </button></>}
    <p className="muted">Hasta 512 MiB. La pista se borra al terminar, al parar o al salir.</p>
    {(error || state?.failed) && <p role="alert">{error || "No se pudo reproducir la pista."}</p>}
  </section>;
}
