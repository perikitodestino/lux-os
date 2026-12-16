// Astro bundles a script once, but its DOM and subscriptions belong to one visit.
export function onPage(selector: string, mount: (signal: AbortSignal) => void | (() => void)) {
  let visit: AbortController | undefined;
  document.addEventListener("astro:before-swap", () => {
    visit?.abort();
    visit = undefined;
  });
  document.addEventListener("astro:page-load", () => {
    if (visit || !document.querySelector(selector)) return;
    visit = new AbortController();
    const dispose = mount(visit.signal);
    if (dispose) visit.signal.addEventListener("abort", dispose, { once: true });
  });
}
