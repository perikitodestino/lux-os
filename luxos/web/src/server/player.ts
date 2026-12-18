import { spawn, execFile, type ChildProcess } from "node:child_process";
import { once } from "node:events";
import { promisify } from "node:util";
import { homedir } from "node:os";
import { mkdir, open, rename, rm } from "node:fs/promises";
import { controlVolumeId } from "./volume";
import { audioCommand } from "./audio-hardware";

const dir = homedir() + "/.local/share/lux-media";
const path = dir + "/session-player.mp3";
const limit = 512 * 1024 * 1024;
let child: ChildProcess | undefined;
let paused = false, uploading = false, failed = false;
let name = "", duration = 0, elapsed = 0, started = 0;
const ready = Promise.all([path, path + ".part"].map(file => rm(file, {force:true})));
let owner: string | undefined;
let expiry: ReturnType<typeof setTimeout>;
let reader: ReadableStreamDefaultReader<Uint8Array> | undefined;

export function renew(session: string) {
  if (owner !== session) return;
  clearTimeout(expiry);
  expiry = setTimeout(() => {
    void serialize(async () => {
      if (owner === session && Date.now() >= deadline) await clear();
    }).catch(console.error);
  }, 120_000);
  deadline = Date.now() + 120_000;
}
let deadline = 0;

async function clear() {
  owner = undefined;
  clearTimeout(expiry);
  void reader?.cancel().catch(() => {});
  await stop();
  await rm(path, {force:true});
  name = "";
  duration = elapsed = 0;
  paused = false;
}

export function occupied() { return !!child || uploading; }
function position() {
  return elapsed + (child && !paused ? (performance.now() - started) / 1000 : 0);
}
export async function status() {
  await ready;
  return { name, duration, position: position(), playing: !!child, paused, uploading, failed };
}

let queue = Promise.resolve();
export function serialize<T>(task: () => Promise<T>) {
  const operation = queue.then(task);
  queue = operation.then(() => {}, () => {});
  return operation;
}

async function stop() {
  if (!child) return;
  const active = child;
  child = undefined;
  const done = once(active, "close");
  active.kill("SIGKILL");
  await done;
}

export async function action(command: string, session: string) {
  await ready;
  if (owner !== session) return;
  if (command === "stop") return clear();
  if (command === "pause" && child && !paused) {
    elapsed = position();
    child.kill("SIGSTOP");
    paused = true;
  }
  if (command !== "play") return;
  if (child) {
    if (paused) {
      started = performance.now();
      child.kill("SIGCONT");
      paused = false;
    }
    return;
  }
  if (!name) throw Error();
  const { stdout } = await audioCommand("wpctl", ["inspect", await controlVolumeId()]);
  const serial = /object\.serial = "(\d+)"/.exec(stdout)?.[1];
  if (!serial) throw Error();
  failed = false;
  started = performance.now();
  child = spawn("pw-play", ["--target", serial, path], { stdio: "ignore" });
  const active = child;
  active.once("close", code => {
    void serialize(async () => {
      if (child !== active) return;
      child = undefined;
      failed = code !== 0;
      await clear();
    }).catch(console.error);
  });
  await once(child, "spawn");
}

export async function upload(request: Request, title: string, session: string) {
  if ((owner && owner !== session) || uploading || !request.body || Number(request.headers.get("content-length")) > limit) throw Error();
  uploading = true;
  owner = session;
  renew(session);
  const tmp = path + ".part";
  try {
    await ready;
    if (owner !== session) return;
    await mkdir(dir, { recursive: true });
    const file = await open(tmp, "w", 0o600);
    try {
      reader = request.body.getReader();
      if (owner !== session) await reader.cancel();
      let size = 0;
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        size += value.byteLength;
        if (size > limit) throw Error();
        await file.writeFile(value);
      }
    } finally { reader = undefined; await file.close(); }
    if (owner !== session) return;
    const result = await promisify(execFile)("ffprobe", ["-v","error","-f","mp3","-select_streams","a:0",
      "-show_entries","stream=codec_name:format=duration","-of","json",tmp], {timeout: 15000});
    const info = JSON.parse(result.stdout);
    const seconds = Number(info.format.duration);
    if (info.streams[0]?.codec_name !== "mp3" || !Number.isFinite(seconds) || seconds <= 0) throw Error();
    await serialize(async () => {
      if (owner !== session) return;
      await stop();
      await rename(tmp, path);
      name = title.slice(0, 180);
      duration = seconds;
      try { await action("play", session); }
      catch (error) { await clear(); throw error; }
    });
  } finally {
    try { await rm(tmp, {force:true}); }
    finally { uploading = false; }
    if (!name && owner === session) {
      owner = undefined;
      clearTimeout(expiry);
    }
  }
}
