import { useEffect, useRef, useState, useSyncExternalStore, type ReactNode } from "react";
import { waapi } from "animejs/waapi";
import {
  ArrowRight, Bell, Check, ChevronRight, Cpu, HardDrive, LockKeyhole,
  Menu, Mic, Pause, Play, PanelLeftClose, PanelLeftOpen, Search, X,
} from "lucide-react";
import { experiments, games, navigation, route, search } from "../lib/catalog";
import { manuallyPaused, subscribeUpdates, toggleUpdates, whileUpdating } from "../lib/updates";
import { issues } from "../lib/device";
import { useHardware, useOverview } from "../lib/observe";
import { size, usage, type Overview } from "../lib/system";

type Overlay = "search" | "alerts" | "menu" | null;
type Props = { path: string; initial: Overview; title: string; subtitle?: string };

function Dialog({ children, name, onClose, drawer = false }: {
  children: ReactNode; name: string; onClose: () => void; drawer?: boolean;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const node = ref.current!;
    const trigger = document.activeElement;
    node.showModal();
    node.querySelector<HTMLInputElement>("input")?.focus();
    if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
      waapi.animate(node, {
        opacity: [0.25, 1], ...(drawer ? { x: ["-20px", "0px"] } : { y: ["-8px", "0px"] }),
        duration: 180, ease: "out(3)",
      });
    }
    return () => {
      node.close();
      if (trigger instanceof HTMLElement && !document.querySelector("dialog[open]")) trigger.focus({ preventScroll: true });
    };
  }, [drawer]);
  return (
    <dialog ref={ref} aria-label={name} className={drawer ? "drawer" : "dialog"}
      onKeyDown={event => {
        if (event.key === "Escape") {
          event.preventDefault();
          event.stopPropagation();
          onClose();
        }
      }}
      onCancel={onClose} onClick={event => { if (event.target === event.currentTarget) onClose(); }}>
      <div className="dialog-inner">{children}</div>
    </dialog>
  );
}

function Finder({ close }: { close: () => void }) {
  const [query, setQuery] = useState("");
  const [selected, setSelected] = useState(0);
  const items = search(query);
  const list = useRef<HTMLDivElement>(null);
  useEffect(() => { list.current?.children[selected]?.scrollIntoView({ block: "nearest" }); }, [selected, query]);
  return (
    <Dialog name="Buscar en LuxOS" onClose={close}>
      <div className="find-box">
        <Search size={20} />
        <input type="search" aria-label="Buscar en LuxOS" placeholder="Buscar secciones, sensores o juegos"
          autoComplete="off" value={query} onChange={e => { setSelected(0); setQuery(e.target.value); }}
          onKeyDown={event => {
            if (!items.length) return;
            if (event.key === "Enter") {
              event.preventDefault();
              list.current?.querySelectorAll("a")[selected]?.click();
            }
            if (event.key === "ArrowDown" || event.key === "ArrowUp") {
              event.preventDefault();
              setSelected((selected + (event.key === "ArrowDown" ? 1 : -1) + items.length) % items.length);
            }
          }} />
        <button type="button" className="icon-btn flat" aria-label="Cerrar búsqueda" onClick={close}><X size={18} /></button>
      </div>
      <span className="sr-only" aria-live="polite">
        {items.length ? items.length + (items.length === 1 ? " resultado. " : " resultados. ") + items[selected].title : "Sin resultados"}
      </span>
      <div className="find-results" ref={list}>
        {items.map(({ title, href, icon: Icon }, index) => (
          <a className="find-link" key={href} href={href} data-selected={selected === index}>
            <Icon size={17} />{title}<ChevronRight size={15} />
          </a>
        ))}
        {!items.length && <p className="muted">No hay coincidencias. Prueba con «cámara» o «clima».</p>}
      </div>
      <div className="find-help">↑ ↓ Seleccionar <span>Intro para abrir</span><span>Esc para salir</span></div>
    </Dialog>
  );
}

function greeting() {
  const now = new Date();
  const timeZone = "Europe/Madrid";
  const hour = Number(new Intl.DateTimeFormat("es-ES", {
    timeZone, hour: "2-digit", hourCycle: "h23",
  }).format(now));
  const day = now.toLocaleDateString("es-ES", { timeZone, weekday: "long", day: "numeric", month: "long" });
  return {
    message: hour >= 6 && hour < 14 ? "Buenos días" : hour >= 14 && hour < 21 ? "Buenas tardes" : "Buenas noches",
    date: day[0].toUpperCase() + day.slice(1),
  };
}

export default function Navigation({ initial, title, path, subtitle }: Props) {
  const paused = useSyncExternalStore(subscribeUpdates, manuallyPaused, () => false);
  const updateLabel = paused ? "Reanudar actualizaciones" : "Pausar actualizaciones";
  const current = route(path);
  const home = current.active === "/";
  const [overlay, setOverlay] = useState<Overlay>(null);
  const [compact, setCompact] = useState(false);
  const [shortcut, setShortcut] = useState("Ctrl K");
  const [welcome, setWelcome] = useState({ message: "Resumen", date: "Estado de Lux" });
  const system = useOverview(initial, home);
  const hardware = useHardware(undefined, home || current.active === "/system/" || overlay === "alerts");
  const alerts = issues(system, hardware);
  const disk = system?.disk;
  const close = () => setOverlay(null);

  useEffect(() => {
    setCompact(document.documentElement.dataset.compact === "true");
    if (/Mac|iPad|iPhone/.test(navigator.platform)) setShortcut("⌘ K");
    if (home) setWelcome(greeting());
    const stopClock = home && whileUpdating(signal => {
      setWelcome(greeting());
      const timer = window.setInterval(() => setWelcome(greeting()), 60_000);
      signal.addEventListener("abort", () => clearInterval(timer), { once: true });
    });
    const key = (event: KeyboardEvent) => {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        if (!event.repeat) setOverlay(value => value === "search" ? null : "search");
      }
    };
    const closeOverlay = () => setOverlay(null);
    document.addEventListener("astro:before-swap", closeOverlay);
    const closeDrawer = () => { if (window.innerWidth > 1040) setOverlay(value => value === "menu" ? null : value); };
    window.addEventListener("keydown", key);
    window.addEventListener("resize", closeDrawer);
    return () => {
      document.removeEventListener("astro:before-swap", closeOverlay);
      if (stopClock) stopClock();
      window.removeEventListener("keydown", key);
      window.removeEventListener("resize", closeDrawer);
    };
  }, [home]);

  function toggle() {
    document.documentElement.dataset.compact = String(!compact);
    setCompact(!compact);
    try { localStorage.setItem("lux.nav", !compact ? "compact" : "full"); } catch { /* Optional preference. */ }
  }

  const sidebar = (mobile = false) => (
    <div className="rail-content">
      <div className="brand-row">
        <a href="/" className="brand" aria-label="LuxOS, inicio"><img src="/lux.svg" width={30} height={30} alt="" /><span>LuxOS</span></a>
        {mobile && <button className="icon-btn flat" onClick={close} aria-label="Cerrar menú"><X size={19} /></button>}
      </div>
      <a href="/system/" className="device-link" title="Diagnóstico del equipo">
        <div className="device-icon"><Cpu size={17} /><i className="dot" data-ok={!paused && !!system} /></div>
        <div className="rail-copy"><strong>{initial.device}</strong><span className="mono">{paused ? "En pausa" : system ? "En línea" : "Sin conexión"}</span></div>
        <ChevronRight aria-hidden="true" size={14} className="rail-copy" />
      </a>
      <nav aria-label="Secciones de LuxOS" className="rail-nav">
        {navigation.map(group => (
          <section key={group.name}>
            <h2 className="mono">{group.name}</h2>
            {group.items.map(({ title, icon: Icon, href }) => {
              const amount = href === "/experiments/" ? experiments.length : href === "/games/" ? games.length : null;
              return href ? (
                <a key={title} href={href} title={title} aria-label={amount !== null ? title + " " + amount : title} aria-current={current.active === href ? "page" : undefined}>
                  <Icon size={17} /><span>{title}</span>{" "}{amount !== null && <small>{amount}</small>}
                </a>
              ) : (
                <span key={title} className="future" role="link" aria-disabled="true" aria-label={title + ", en desarrollo"}
                  title={title + " · En desarrollo"}>
                  <Icon size={17} /><span>{title}</span><LockKeyhole className="soon" size={12} />
                </span>
              );
            })}
          </section>
        ))}
      </nav>
      <div className="rail-footer">
        {disk && <a className="disk-link" href="/system/#resources" title="Almacenamiento">
          <div className="row mono"><span>Almacenamiento</span><strong>{usage(disk)} %</strong></div>
          <div><b>{size(disk.used)}</b><span> / {size(disk.total)}</span></div>
          <div className="meter"><i style={{ width: usage(disk) + "%" }} /></div>
        </a>}
        {mobile ? <a href="/system/" className="rail-bottom"><HardDrive size={17} />Recursos del sistema</a> : (
          <button className="rail-bottom" onClick={toggle} aria-label={compact ? "Ampliar menú" : "Contraer menú"}
            title={compact ? "Ampliar menú" : "Contraer menú"}>
            {compact ? <PanelLeftOpen size={17} /> : <PanelLeftClose size={17} />}<span>Contraer menú</span>
          </button>
        )}
      </div>
    </div>
  );

  return (
    <>
      <aside className="rail">{sidebar()}</aside>
      <header className="page-header shell-width">
        <button className="icon-btn open-menu" aria-label="Abrir menú" onClick={() => setOverlay("menu")}><Menu size={19} /></button>
        <a href="/" className="mobile-home" aria-label="LuxOS, inicio"><img alt="" src="/lux.svg" width={28} height={28} /></a>
        <div className="intro">
          <div className="crumb mono">
            {current.back ? <a href={current.back.href}>{current.back.title}</a> : <span>{current.category}</span>}
            <span aria-hidden="true">/</span><strong>{title}</strong>
          </div>
          <h1>{home ? welcome.message : title}</h1>
          {home ? <div className="subheading">
            {!system && !paused ? "Esperando conexión con la Pi" : welcome.date}
            {!paused && system && <a href="/system/" className="chip live"><i className="dot" data-ok="true" />En línea</a>}
          </div> : subtitle && <p className="subheading">{subtitle}</p>}
        </div>
        <div className="top-actions">
          {home && <a className="btn primary quick-talk" href="/conversation/" aria-label="Hablar con Lux"><Mic size={16} /><span>Hablar con Lux</span></a>}
          <button className="search-trigger" onClick={() => setOverlay("search")} aria-label={"Buscar en LuxOS " + shortcut} aria-keyshortcuts="Control+k Meta+k">
            <Search size={16} /><span>Buscar en LuxOS</span>{" "}<kbd>{shortcut}</kbd>
          </button>
          <div className="update-control">
            <button type="button" className="icon-btn update-trigger" data-paused={paused}
              aria-label={updateLabel} title={updateLabel + " de esta pestaña"} onClick={toggleUpdates}>
              {paused ? <Play size={16} fill="currentColor" /> : <Pause size={16} fill="currentColor" />}
            </button>
            <span className="pause-note" role="status">{paused && "Datos en pausa"}</span>
          </div>
          <button className="icon-btn alert-trigger" aria-label="Estado de los dispositivos" title="Estado de los dispositivos"
            onClick={() => setOverlay("alerts")}>
            <Bell size={17} />{alerts.length > 0 && <i />}
          </button>
        </div>
      </header>
      {!paused && !home && !system && <p className="warning banner" role="alert">Sin conexión con el panel. Intentando reconectar…</p>}
      {overlay === "menu" && <Dialog name="Menú" onClose={close} drawer>{sidebar(true)}</Dialog>}
      {overlay === "search" && <Finder close={close} />}
      {overlay === "alerts" && (
        <Dialog name="Estado de los dispositivos" onClose={close}>
          <div className="dialog-title row"><h2>Estado de los dispositivos</h2><button className="icon-btn flat" onClick={close} aria-label="Cerrar"><X size={18} /></button></div>
          <div className="find-results">
            {alerts.map(item => (
              <a key={item.title} href={item.href} className="find-link">
                <i className="dot" /><div><strong>{item.title}</strong><p className="muted">{item.info}</p></div><ChevronRight size={16} />
              </a>
            ))}
            {!alerts.length && (hardware ? <p className="inline"><Check size={18} />Sin incidencias detectadas.</p> : <p>{paused ? "Reanuda los datos para consultar los dispositivos." : "Consultando dispositivos…"}</p>)}
          </div>
          <div className="dialog-footer"><a href="/system/" className="btn">Ver diagnóstico<ArrowRight size={16} /></a></div>
        </Dialog>
      )}
    </>
  );
}
