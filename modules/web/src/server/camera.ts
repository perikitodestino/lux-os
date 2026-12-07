import { execFile, spawn } from "node:child_process";
import { Buffer } from "node:buffer";
import { promisify } from "node:util";

import type { CameraPresence, Presence } from "../lib/status";

type Frame = Buffer;
type Listener = { frame: (frame: Frame) => void; close: () => void };
const boundary = "lux-frame";
const startMarker = Buffer.from([255, 216]);
const endMarker = Buffer.from([255, 217]);
const maxFrameBytes = 2 * 1024 * 1024;
const headers = { "Cache-Control": "no-store" };
const exec = promisify(execFile);
const cameraCheckInterval = 15_000;
let cameraPresence: CameraPresence = "unknown";
let cameraCheckedUntil = 0;
let checkingCamera: Promise<void> | undefined;

function rememberCamera(state: CameraPresence) {
  cameraPresence = state;
  cameraCheckedUntil = Date.now() + cameraCheckInterval;
}

async function listCamera(): Promise<Presence> {
  try {
    const { stdout, stderr } = await exec("rpicam-hello", ["--list-cameras"], {
      timeout: 1800,
      maxBuffer: 2 * 1024 * 1024,
      env: { ...process.env, LC_ALL: "C" },
    });
    const list = stdout + stderr;
    if (/^\s*\d+\s*:\s*\S+/m.test(list)) return "available";
    if (/no cameras? available/i.test(list)) return "missing";
  } catch (error) {
    const result = error as { stdout?: string; stderr?: string };
    if (/no cameras? available/i.test((result.stdout ?? "") + (result.stderr ?? ""))) return "missing";
  }
  return "unknown";
}

class CameraSession {
  private readonly child = spawn("rpicam-vid", [
    "--nopreview", "--timeout", "0", "--codec", "mjpeg",
    "--width", "640", "--height", "480", "--framerate", "15",
    "--quality", "82", "--output", "-",
  ], { stdio: ["ignore", "pipe", "pipe"] });

  private listeners = new Set<Listener>();
  private buffer = Buffer.alloc(0);
  private lastFrame: Frame | undefined;
  private stderr = "";
  private idleTimer?: ReturnType<typeof setTimeout>;
  private killTimer?: ReturnType<typeof setTimeout>;
  private watchdog = setTimeout(() => {
    rememberCamera("unavailable");
    this.stop();
  }, 6000);
  closing = false;
  readonly closed = new Promise<void>((resolve) => {
    this.child.once("close", (code) => {
      if (!this.closing) {
        rememberCamera("unavailable");
        if (code !== 0) console.error("rpicam-vid dejó de funcionar", code, this.stderr);
      }
      this.closing = true;
      clearTimeout(this.idleTimer);
      clearTimeout(this.watchdog);
      clearTimeout(this.killTimer);
      for (const listener of this.listeners) listener.close();
      this.listeners.clear();
      resolve();
    });
  });

  constructor() {
    this.child.on("error", (error) => console.error("No se pudo abrir rpicam-vid", error));
    this.child.stderr.on("data", (chunk: Buffer) => {
      this.stderr = (this.stderr + chunk.toString()).slice(-2048);
    });
    this.child.stdout.on("data", (chunk: Buffer) => this.readFrames(chunk));
  }

  private stop() {
    if (this.closing) return;
    this.closing = true;
    this.child.kill("SIGTERM");
    this.killTimer = setTimeout(() => this.child.kill("SIGKILL"), 1500);
  }

  private readFrames(chunk: Buffer) {
    this.buffer = Buffer.concat([this.buffer, chunk]);
    while (this.buffer.length) {
      const start = this.buffer.indexOf(startMarker);
      if (start < 0) {
        this.buffer = this.buffer.subarray(-1);
        return;
      }
      const end = this.buffer.indexOf(endMarker, start + startMarker.length);
      if (end < 0) {
        this.buffer = this.buffer.length - start > maxFrameBytes
          ? Buffer.alloc(0)
          : this.buffer.subarray(start);
        return;
      }
      this.lastFrame = this.buffer.subarray(start, end + endMarker.length);
      this.buffer = this.buffer.subarray(end + endMarker.length);
      rememberCamera("available");
      this.watchdog.refresh();
      for (const listener of this.listeners) listener.frame(this.lastFrame);
    }
  }

  subscribe(listener: Listener) {
    clearTimeout(this.idleTimer);
    this.listeners.add(listener);
    return () => {
      if (this.listeners.delete(listener) && this.listeners.size === 0) {
        this.idleTimer = setTimeout(() => this.stop(), 1200);
      }
    };
  }

  ready(signal: AbortSignal): Promise<Frame | undefined> {
    if (signal.aborted || this.closing) return Promise.resolve(undefined);
    if (this.lastFrame) return Promise.resolve(this.lastFrame);
    return new Promise((resolve) => {
      const abort = () => finish();
      const finish = (frame?: Frame) => {
        clearTimeout(timeout);
        signal.removeEventListener("abort", abort);
        unsubscribe();
        resolve(frame);
      };
      const unsubscribe = this.subscribe({ frame: finish, close: abort });
      const timeout = setTimeout(abort, 5500);
      signal.addEventListener("abort", abort, { once: true });
    });
  }
}

let session: CameraSession | undefined;

async function getCamera(signal: AbortSignal) {
  const active = session;
  if (active?.closing) await active.closed;
  if (signal.aborted) return;
  if (session?.closing) session = undefined;
  const camera = session ??= new CameraSession();
  const frame = await camera.ready(signal);
  if (frame && !signal.aborted && !camera.closing) return { camera, frame };
  if (!signal.aborted && session === camera) rememberCamera("unavailable");
}

async function checkCamera() {
  const state = await listCamera();
  if (state !== "available" && (!session || session.closing)) {
    rememberCamera(state);
    return;
  }
  const frame = await getCamera(AbortSignal.timeout(8000));
  if (!frame) rememberCamera("unavailable");
}

export function getCameraPresence(): CameraPresence {
  if (!checkingCamera && Date.now() >= cameraCheckedUntil) {
    checkingCamera = checkCamera()
      .catch(() => rememberCamera("unknown"))
      .finally(() => { checkingCamera = undefined; });
  }
  return cameraPresence;
}

function unavailable() {
  return Response.json({ error: "No se pudo abrir la cámara de Lux." }, { status: 503, headers });
}

export async function videoResponse(signal: AbortSignal) {
  const stream = await getCamera(signal);
  if (!stream) return unavailable();
  const { camera, frame } = stream;
  let release = () => {};
  const body = new ReadableStream<Uint8Array>({
    start(controller) {
      const send = (jpeg: Frame) => {
        if ((controller.desiredSize ?? 0) <= 0) return;
        const head = Buffer.from(`--${boundary}\r\nContent-Type: image/jpeg\r\nContent-Length: ${jpeg.length}\r\n\r\n`);
        controller.enqueue(Buffer.concat([head, jpeg, Buffer.from("\r\n")]));
      };
      const close = () => {
        release();
        controller.close();
      };
      const unsubscribe = camera.subscribe({ frame: send, close });
      release = () => {
        signal.removeEventListener("abort", close);
        unsubscribe();
      };
      signal.addEventListener("abort", close, { once: true });
      send(frame);
    },
    cancel() { release(); },
  });
  return new Response(body, {
    headers: { ...headers, "Content-Type": `multipart/x-mixed-replace; boundary=${boundary}` },
  });
}

export async function photoResponse(signal: AbortSignal) {
  const shot = await getCamera(signal);
  if (!shot) return unavailable();
  const timestamp = new Date().toISOString().replaceAll(":", "-").slice(0, 19);
  return new Response(new Uint8Array(shot.frame), {
    headers: {
      ...headers, "Content-Type": "image/jpeg",
      "Content-Disposition": `attachment; filename="lux-${timestamp}.jpg"`,
    },
  });
}
