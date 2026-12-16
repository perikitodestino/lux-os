import assert from "node:assert/strict";
import { test } from "node:test";
import { existsSync } from "node:fs";

import { destinations, experiments, games, navigation, route, search } from "../../luxos/web/src/lib/catalog.ts";
import { driveState } from "../../luxos/web/src/lib/drive.ts";
import { issues, missingAudio, portText } from "../../luxos/web/src/lib/device.ts";
import { unknownStatus } from "../../luxos/web/src/lib/status.ts";
import { duration, measure, traffic, usage } from "../../luxos/web/src/lib/system.ts";

test("CPU is a delta and traffic uses elapsed time, not the nominal timer", () => {
  const start = { total: 4000, idle: 2000, received: 8192, sent: 700, time: 1000 };
  const end = { total: 4500, idle: 2400, received: 11192, sent: 1300, time: 2500 };
  assert.deepEqual(measure(start, end), { cpu: 20, incoming: 2000, outgoing: 400, at: 2500 });
  assert.equal(measure(start, { ...end, idle: 2500 }).cpu, 0);
  assert.equal(measure(start, { ...end, idle: 2000 }).cpu, 100);
});

test("cold start, counter resets and long gaps never become false spikes", () => {
  const sample = { total: 200, idle: 50, received: 800, sent: 400, time: 5000 };
  for (const before of [undefined, sample, { ...sample, time: -5000 }]) {
    assert.deepEqual(measure(before, sample), { at: sample.time, cpu: null, incoming: null, outgoing: null });
  }
  assert.deepEqual(measure({ ...sample, total: 1000, received: 900, time: 3000 }, sample),
    { at: 5000, cpu: null, incoming: null, outgoing: 0 });
});

test("network totals skip the loopback interface and preserve absent readings", () => {
  const loopback = " lo: 900 1 0 0 0 0 0 0 900 1 0 0 0 0 0 0";
  const wireless = " wlan0: 123 0 0 0 0 0 0 0 5 0 0 0 0 0 0 0";
  const cable = " eth0: 27 0 0 0 0 0 0 0 15 0 0 0 0 0 0 0";
  assert.deepEqual(traffic([loopback, wireless, cable, "invalid:"].join("\n")), { received: 150, sent: 20 });
  assert.deepEqual(traffic(loopback), { received: null, sent: null });
  assert.deepEqual(traffic(""), { received: null, sent: null });
});

test("time and occupancy remain legible across day boundaries", () => {
  assert.equal(duration(3540), "59 min");
  assert.equal(duration(3660), "1 h 1 min");
  assert.equal(duration(90000), "1 d 1 h");
  assert.equal(usage({ used: 265, total: 1000 }), 27);
});

test("disabled destinations never become search results or active links", () => {
  const entries = navigation.flatMap(group => group.items);
  const links = destinations.map(item => item.href);
  assert.equal(new Set(links).size, links.length);
  for (const item of entries.filter(entry => !entry.href)) {
    assert.ok(!destinations.includes(item));
  }
  for (const item of destinations) {
    const root = "../../luxos/web/src/pages" + item.href;
    const files = [root + "index.astro", root.slice(0, -1) + ".astro"];
    assert.ok(files.some(file => existsSync(new URL(file, import.meta.url))), item.href);
    assert.ok(search(item.title).includes(item), item.title);
  }
  assert.equal(search("camara")[0].href, "/camera/");
  assert.ok(search("DHT11").some(item => item.href === "/experiments/climate/"));
  assert.ok(search("gp16").some(item => item.href === "/flight/"));
});

test("games and bench projects keep independent breadcrumbs, including legacy URLs", () => {
  for (const [items, section] of [[games, "/games/"], [experiments, "/experiments/"]]) {
    for (const item of items) {
      assert.equal(route(item.href).active, section);
      assert.equal(route(item.href.slice(0, -1)).back.href, section);
    }
  }
  assert.equal(route("/").active, "/");
  assert.equal(route("/drive").back, undefined);
});

test("unknown jack presence is distinct from a disconnected USB audio device", () => {
  const port = { state: "available", jack: "unknown" };
  const ok = { ...unknownStatus, microphone: port, speaker: port };
  assert.equal(portText(port), "Puerto disponible");
  assert.equal(missingAudio(ok), false);
  assert.equal(missingAudio({ ...ok, speaker: { ...port, jack: "unplugged" } }), true);
  assert.equal(missingAudio({ ...ok, microphone: { ...port, state: "missing" } }), true);
});

test("network loss is not reported as multiple disconnected peripherals", () => {
  const hardware = { ...unknownStatus, speaker: { state: "available", jack: "unknown" }, pico: "missing", camera: "missing",
    microphone: { state: "missing", jack: "unknown" } };
  assert.equal(issues(null, hardware).length, 1);
  assert.deepEqual(issues({ units: {} }, hardware).map(i => i.href).sort(), ["/audio/", "/camera/", "/system/"]);
});

test("USB alone does not establish a GameSir connection or an order for the wheels", () => {
  const valid = { link: "connected", wheels: [21, 33, 25, 30], buttons: ["Y"], report: "8080827f0800" };
  const state = driveState(valid);
  assert.deepEqual(state.commands, valid.wheels);
  assert.deepEqual(state.bytes, [128, 128, 130, 127, 8, 0]);
  assert.deepEqual(state.active, ["Y"]);
  for (const invalid of [{ link: "offline" }, { ...valid, wheels: [1, 2] }, { ...valid, wheels: [10, 0, 0, 105] }]) {
    const next = driveState(invalid);
    assert.equal(next.connected, false);
    assert.equal(next.fresh, false);
    assert.deepEqual(next.commands, [0, 0, 0, 0]);
  }
  assert.equal(driveState({ ...valid, link: "scanning", wheels: [0, 0, 0, 0] }).connected, false);
  assert.equal(driveState({ ...valid, report: "80" }).bytes, undefined);
});

test("tab suspension cancels pending reads, ignores late results and respects manual pause", async t => {
  const events = new EventTarget();
  const doc = Object.assign(new EventTarget(), { hidden: false });
  const storage = new Map();
  globalThis.window = events;
  globalThis.document = doc;
  globalThis.sessionStorage = {
    getItem: key => storage.get(key), setItem: (key, value) => storage.set(key, value),
  };
  t.after(() => {
    delete globalThis.window;
    delete globalThis.document;
    delete globalThis.sessionStorage;
  });
  const { pollUpdates, toggleUpdates, manuallyPaused } = await import("../../luxos/web/src/lib/updates.ts");
  const calls = [];
  const results = [];
  const stop = pollUpdates(async signal => {
    const { promise, resolve } = Promise.withResolvers();
    calls.push({ signal, resolve });
    const data = await promise;
    if (!signal.aborted) results.push(data);
  }, 5000);
  t.after(stop);
  function hide(hidden) {
    doc.hidden = hidden;
    doc.dispatchEvent(new Event("visibilitychange"));
  }
  assert.equal(calls.length, 1);
  hide(true);
  assert.ok(calls[0].signal.aborted);
  hide(false);
  hide(false);
  assert.equal(calls.length, 2);
  calls[1].resolve("new");
  calls[0].resolve("old");
  await Promise.resolve();
  assert.deepEqual(results, ["new"]);
  toggleUpdates();
  hide(true);
  hide(false);
  events.dispatchEvent(new Event("pagehide"));
  events.dispatchEvent(new Event("pageshow"));
  assert.equal(manuallyPaused(), true);
  assert.equal(calls.length, 2);
  toggleUpdates();
  assert.equal(calls.length, 3);
  stop();
  assert.ok(calls[2].signal.aborted);
  hide(true);
  hide(false);
  assert.equal(calls.length, 3);
});

test("client navigation mounts a script once per visit and disposes it before leaving", async t => {
  const { onPage } = await import("../../luxos/web/src/lib/page.ts");
  let onSensor = false;
  const doc = Object.assign(new EventTarget(), { querySelector: () => onSensor });
  globalThis.document = doc;
  t.after(() => { delete globalThis.document; });
  const events = [];
  onPage("#sensor", signal => {
    events.push("start");
    signal.addEventListener("abort", () => events.push("abort"));
    return () => events.push("stop");
  });
  const load = () => doc.dispatchEvent(new Event("astro:page-load"));
  const leave = () => doc.dispatchEvent(new Event("astro:before-swap"));
  load();
  for (let i = 0; i < 2; i++) {
    onSensor = true;
    load();
    load();
    leave();
    onSensor = false;
    load();
    leave();
  }
  assert.deepEqual(events, ["start", "abort", "stop", "start", "abort", "stop"]);
});
