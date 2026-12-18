import { spawn, execFile, type ChildProcess } from "node:child_process";
import { once } from "node:events";
import { promisify } from "node:util";
import { homedir } from "node:os";
import { mkdir, open, rename, rm, readFile, writeFile } from "node:fs/promises";
import { controlVolumeId } from "./volume";
import { audioCommand } from "./audio-hardware";

const dir = homedir() + "/.local/share/lux-media";
const path = dir + "/player.mp3";
const limit = 512 * 1024 * 1024;
let child: ChildProcess | undefined;
let paused = false, uploading = false, failed = false;
let name = "", duration = 0, elapsed = 0, started = 0;
const ready = readFile(path + ".json", "utf8").then(data => {
  ({ name, duration } = JSON.parse(data));
}).catch(() => {});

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
  const done = once(child, "close");
  child.kill("SIGKILL");
  await done;
}

export async function action(command: string) {
  await ready;
  if (command === "stop") return stop();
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
  child.once("close", (code, signal) => {
    failed = code !== 0 && signal !== "SIGKILL";
    child = undefined;
    paused = false;
    elapsed = 0;
  });
  await once(child, "spawn");
}

export async function upload(request: Request, title: string) {
  if (uploading || !request.body || Number(request.headers.get("content-length")) > limit) throw Error();
  uploading = true;
  const tmp = path + ".part";
  try {
    await mkdir(dir, { recursive: true });
    const file = await open(tmp, "w", 0o600);
    try {
      const reader = request.body.getReader();
      let size = 0;
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        size += value.byteLength;
        if (size > limit) throw Error();
        await file.writeFile(value);
      }
    } finally { await file.close(); }
    const result = await promisify(execFile)("ffprobe", ["-v","error","-f","mp3","-select_streams","a:0",
      "-show_entries","stream=codec_name:format=duration","-of","json",tmp], {timeout: 15000});
    const info = JSON.parse(result.stdout);
    const seconds = Number(info.format.duration);
    if (info.streams[0]?.codec_name !== "mp3" || !Number.isFinite(seconds) || seconds <= 0) throw Error();
    await serialize(async () => {
      await ready;
      await stop();
      await rename(tmp, path);
      name = title.slice(0, 180);
      duration = seconds;
      await writeFile(path + ".json", JSON.stringify({name, duration}));
      await action("play");
    });
  } finally {
    uploading = false;
    await rm(tmp, {force:true});
  }
}
