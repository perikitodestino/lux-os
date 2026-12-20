import { useLayoutEffect, useRef, useState, type KeyboardEvent } from "react";
import { Check, ChevronDown, ChevronRight } from "lucide-react";

const families = [
  { prefix: "es_ES-", label: "Piper" },
  { prefix: "mini/", label: "Kitten" },
  { prefix: "kokoro/", label: "Kokoro" },
];

type Props = {
  options: string[][];
  available: string[];
  value: string;
  saving: boolean;
  onChange: (key: string) => void;
};

function items(menu: HTMLElement) {
  return Array.from(menu.querySelectorAll<HTMLButtonElement>(":scope > button:enabled, :scope > .voice-family > button:enabled"));
}

export default function VoiceMenu({ options, available, value, saving, onChange }: Props) {
  const [open, setOpen] = useState(false);
  const [family, setFamily] = useState("");
  const trigger = useRef<HTMLButtonElement>(null);
  const menu = useRef<HTMLDivElement>(null);
  const submenu = useRef<HTMLDivElement>(null);
  const pending = useRef<{ timer: number; next: string; x: number } | null>(null);
  const focusOnOpen = useRef<"first" | "last" | null>(null);
  const selected = options.find(([key]) => key === value)?.[1];

  function cancelHover() {
    if (pending.current) window.clearTimeout(pending.current.timer);
    pending.current = null;
  }

  function close() {
    cancelHover();
    setFamily("");
    setOpen(false);
  }

  function hover(next: string, x: number) {
    cancelHover();
    if (!family || family === next) return setFamily(next);
    const timer = window.setTimeout(() => {
      pending.current = null;
      if (submenu.current?.contains(document.activeElement)) {
        menu.current?.querySelector<HTMLButtonElement>('[aria-expanded="true"]')?.focus();
      }
      setFamily(next);
    }, 125);
    pending.current = { timer, next, x };
  }

  useLayoutEffect(() => {
    if (!open) return;
    const button = trigger.current!;
    const panel = menu.current!;
    const outside = (event: Event) => {
      if (!button.parentElement?.contains(event.target as Node)) close();
    };
    function place() {
      const { clientWidth: width, clientHeight: height } = document.documentElement;
      const rect = button.getBoundingClientRect();
      const subWidth = Math.min(184, Math.round(width * 0.37));
      // Reserve space from the start so the row never moves under the pointer.
      panel.style.width = Math.min(Math.max(rect.width, 212), width - subWidth - 16) + "px";
      panel.style.left = Math.min(rect.left, width - panel.offsetWidth - subWidth - 8) + "px";
      const fit = (top: number, size: number) => Math.max(8, Math.min(top, height - size - 8));
      const above = rect.bottom + panel.offsetHeight + 13 > height && rect.top > height - rect.bottom;
      panel.style.top = fit(above ? rect.top - panel.offsetHeight - 5 : rect.bottom + 5, panel.offsetHeight) + "px";
      const sub = submenu.current;
      if (sub) {
        sub.style.width = subWidth + "px";
        sub.style.left = panel.getBoundingClientRect().right - 1 + "px";
        sub.style.top = fit(sub.parentElement!.getBoundingClientRect().top, sub.offsetHeight) + "px";
      }
    }
    place();
    if (focusOnOpen.current) {
      items(submenu.current ?? panel).at(focusOnOpen.current === "last" ? -1 : 0)?.focus();
      focusOnOpen.current = null;
    }
    const controller = new AbortController();
    const { signal } = controller;
    document.addEventListener("pointerdown", outside, { signal, capture: true });
    document.addEventListener("focusin", outside, { signal });
    // Keep the flyout while moving diagonally across another row towards it.
    window.addEventListener("pointermove", ({ clientX: x, clientY: y }) => {
      if (!pending.current || x <= pending.current.x || !submenu.current) return;
      const box = submenu.current.getBoundingClientRect();
      if (x <= box.left && y >= box.top && y <= box.bottom) hover(pending.current.next, x);
    }, { signal });
    window.addEventListener("blur", close, { signal });
    window.addEventListener("resize", place, { signal });
    window.addEventListener("scroll", place, { signal, capture: true });
    return () => {
      controller.abort();
      cancelHover();
    };
  }, [open, family]);

  function keydown(event: KeyboardEvent<HTMLDivElement>) {
    const { key } = event;
    if (key === "Tab") { close(); return; }
    const current = event.target as HTMLButtonElement;
    const inside = submenu.current?.contains(current);
    if (key === "Escape" || (key === "ArrowLeft" && family)) {
      if (family) {
        menu.current?.querySelector<HTMLButtonElement>('[aria-expanded="true"]')?.focus();
        setFamily("");
      } else {
        close();
        trigger.current?.focus();
      }
    } else if (key === "ArrowRight" && current.getAttribute("role") === "menuitem") {
      current.click();
    } else if (["ArrowDown", "ArrowUp", "Home", "End"].includes(key)) {
      const panel = inside ? submenu.current! : menu.current!;
      const choices = items(panel);
      const index = choices.indexOf(current);
      const step = key === "ArrowUp" ? -1 : 1;
      const next = key === "Home" ? 0 : key === "End" ? choices.length - 1 :
        (index + step + choices.length) % choices.length;
      if (!inside) setFamily("");
      choices[next]?.focus();
    } else return;
    cancelHover();
    event.preventDefault();
    event.stopPropagation();
  }

  function voice([key, name]: string[], nested = false) {
    return <button type="button" key={key} role="menuitemradio" aria-checked={key === value}
      disabled={!available.includes(key)} tabIndex={-1} onClick={() => {
        close();
        trigger.current?.focus();
        if (key !== value) onChange(key);
      }}>
      {nested ? name.split(" · ").at(-1) : name}
      {key === value && <Check size={16} aria-hidden="true"/>}
    </button>;
  }

  return <div className="voice-picker">
    <button type="button" id="classic-voice" ref={trigger} disabled={!value} aria-disabled={saving || !value}
      aria-labelledby="classic-voice-label classic-voice" aria-haspopup="menu" aria-expanded={open}
      onClick={() => {
        if (saving) return;
        if (open) return close();
        focusOnOpen.current = "first";
        setOpen(true);
      }}
      onKeyDown={event => {
        if (saving) return;
        if (event.key === "ArrowDown" || event.key === "ArrowUp") {
          event.preventDefault();
          focusOnOpen.current = event.key === "ArrowUp" ? "last" : "first";
          setOpen(true);
        }
      }}>
      <span>{selected || (saving ? "Consultando…" : "Sin conexión")}</span>
      <ChevronDown size={16} aria-hidden="true"/>
    </button>
    {open && <div role="menu" aria-labelledby="classic-voice-label" className="voice-menu"
      ref={menu} onKeyDown={keydown}>
      {options.map(option => {
        const [key] = option;
        const group = families.find(item => key.startsWith(item.prefix));
        if (!group) return voice(option);
        const { prefix, label } = group;
        const children = options.filter(([id]) => id.startsWith(prefix));
        if (key !== children[0][0]) return null;
        const enabled = children.some(([id]) => available.includes(id));
        const expanded = family === prefix;
        const active = value.startsWith(prefix);
        return <div key={prefix} className="voice-family" role="none"
          onPointerEnter={event => { if (event.pointerType === "mouse" && enabled) hover(prefix, event.clientX); }}
          onPointerLeave={event => { if (event.pointerType === "mouse") hover("", event.clientX); }}>
          <button type="button" role="menuitem" aria-haspopup="menu" aria-expanded={expanded}
            aria-current={active || undefined} aria-description={active ? selected : undefined}
            disabled={!enabled} tabIndex={-1}
            onClick={() => {
              cancelHover();
              if (expanded) return items(submenu.current!)[0]?.focus();
              focusOnOpen.current = "first";
              setFamily(prefix);
            }}>
            <span>{label}</span>
            {active && <Check size={16} aria-hidden="true"/>}
            <ChevronRight size={16} aria-hidden="true"/>
          </button>
          {expanded && <div className="voice-menu" role="menu" aria-label={label} ref={submenu}>
            {children.map(child => voice(child, true))}
          </div>}
        </div>;
      })}
    </div>}
  </div>;
}
