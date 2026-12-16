import { execFile, spawn } from "node:child_process";
import { Buffer } from "node:buffer";
import { readdir } from "node:fs/promises";
import { promisify } from "node:util";

import type { CameraSource } from "../lib/camera";
import type { CameraPresence, Presence } from "../lib/status";
import { visionStream, type VisionDetector } from "./vision-stream";

type Frame = Buffer;
export type CameraListener = { frame: (frame: Frame) => void; close: () => void };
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
let usbPresence: CameraPresence = "unknown";
let usbCheckedUntil = 0;
let checkingUsb: Promise<void> | undefined;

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
  private readonly child;

  private listeners = new Set<CameraListener>();
  private buffer = Buffer.alloc(0);
  private lastFrame: Frame | undefined;
  private stderr = "";
  private idleTimer?: ReturnType<typeof setTimeout>;
  private killTimer?: ReturnType<typeof setTimeout>;
  private watchdog = setTimeout(() => {
    this.remember("unavailable");
    this.stop();
  }, 6000);
  closing = false;
  readonly closed: Promise<void>;

  constructor(command: string, args: string[], private readonly remember: (state: CameraPresence) => void) {
    this.child = spawn(command, args, { stdio: ["ignore", "pipe", "pipe"] });
    this.closed = new Promise<void>((resolve) => {
      this.child.once("close", (code) => {
        if (!this.closing) {
          this.remember("unavailable");
          if (code !== 0) console.error(`${command} dejó de funcionar`, code, this.stderr);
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
    this.child.on("error", (error) => console.error(`No se pudo abrir ${command}`, error));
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
      this.remember("available");
      this.watchdog.refresh();
      for (const listener of this.listeners) listener.frame(this.lastFrame);
    }
  }

  subscribe(listener: CameraListener) {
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

const sessions: Partial<Record<CameraSource, CameraSession>> = {};

async function findUsbCamera() {
  try {
    const devices = await readdir("/dev/v4l/by-id");
    const capture = devices.filter((name) => name.startsWith("usb-") && name.endsWith("-video-index0")).sort();
    const name = capture.find((item) => item.startsWith("usb-046d_MX_Brio_")) ?? capture[0];
    return name ? `/dev/v4l/by-id/${name}` : undefined;
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code !== "ENOENT") throw error;
  }
}

export async function cameraInputs() {
  const [usb, csi] = await Promise.all([
    findUsbCamera().then(Boolean).catch(() => undefined),
    sessions.csi && !sessions.csi.closing ? Promise.resolve("available") : listCamera(),
  ]);
  return { usb: usb ?? false, csi: csi === "available" };
}

function rememberUsb(state: CameraPresence) {
  usbPresence = state;
  usbCheckedUntil = Date.now() + cameraCheckInterval;
}

async function getCamera(signal: AbortSignal, source: CameraSource) {
  const device = source === "usb" ? await findUsbCamera() : undefined;
  const active = sessions[source];
  if (active?.closing) await active.closed;
  if (signal.aborted) return;
  if (source === "usb" && !device) {
    rememberUsb("missing");
    return;
  }
  if (sessions[source]?.closing) delete sessions[source];
  const camera = sessions[source] ??= device
    ? new CameraSession("ffmpeg", [
      "-nostdin", "-hide_banner", "-loglevel", "error", "-f", "v4l2", "-input_format", "mjpeg",
      "-video_size", "1280x720", "-framerate", "15", "-i", device,
      "-an", "-c:v", "copy", "-f", "mjpeg", "-",
    ], rememberUsb)
    : new CameraSession("rpicam-vid", [
      "--nopreview", "--timeout", "0", "--codec", "mjpeg",
      "--width", "640", "--height", "480", "--framerate", "15",
      "--quality", "82", "--output", "-",
    ], rememberCamera);
  const frame = await camera.ready(signal);
  if (frame && !signal.aborted && !camera.closing) return { camera, frame };
  if (!signal.aborted && sessions[source] === camera) {
    (source === "usb" ? rememberUsb : rememberCamera)("unavailable");
  }
}

async function checkCamera() {
  const state = await listCamera();
  if (state !== "available" && (!sessions.csi || sessions.csi.closing)) {
    rememberCamera(state);
    return;
  }
  const frame = await getCamera(AbortSignal.timeout(8000), "csi");
  if (!frame) rememberCamera("unavailable");
}

export function getCameraPresence(): CameraPresence {
  if (!checkingCamera && Date.now() >= cameraCheckedUntil) {
    checkingCamera = checkCamera()
      .catch(() => rememberCamera("unknown"))
      .finally(() => { checkingCamera = undefined; });
  }
  if (!checkingUsb && Date.now() >= usbCheckedUntil) {
    checkingUsb = findUsbCamera()
      .then((device) => rememberUsb(device ? "available" : "missing"))
      .catch(() => rememberUsb("unknown"))
      .finally(() => { checkingUsb = undefined; });
  }
  if (cameraPresence === "available" || usbPresence === "available") return "available";
  if (cameraPresence === "missing" && usbPresence === "missing") return "missing";
  if (cameraPresence === "unavailable" || usbPresence === "unavailable") return "unavailable";
  return "unknown";
}

function unavailable() {
  return Response.json({ error: "No se pudo abrir la cámara de Lux." }, { status: 503, headers });
}

export async function trackingResponse(signal: AbortSignal, detector: VisionDetector = "face") {
  const stream = await getCamera(signal, "usb");
  if (!stream) return unavailable();
  return visionStream(detector, signal, stream.frame, (listener) => stream.camera.subscribe(listener));
}

export async function videoResponse(signal: AbortSignal, source: CameraSource) {
  const stream = await getCamera(signal, source);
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

export async function photoResponse(signal: AbortSignal, source: CameraSource) {
  const shot = await getCamera(signal, source);
  if (!shot) return unavailable();
  const timestamp = new Date().toISOString().replaceAll(":", "-").slice(0, 19);
  return new Response(new Uint8Array(shot.frame), {
    headers: {
      ...headers, "Content-Type": "image/jpeg",
      "Content-Disposition": `attachment; filename="lux-${timestamp}.jpg"`,
    },
  });
}
