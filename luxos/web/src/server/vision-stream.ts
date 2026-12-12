import { spawn } from "node:child_process";
import { homedir } from "node:os";
import { join, resolve } from "node:path";
import { createInterface } from "node:readline";
import type { CameraListener } from "./camera";

const vision = join(homedir(), ".local/share/lux-vision");
const cameraScripts = resolve("../pi5/modules/vision");
const detectors = {
  face: { env: "venv", script: "face_tracking.py", model: "face_detection_yunet_2023mar.onnx" },
  gestures: { env: "hands-venv", script: "hand_gestures.py", model: "hand_landmarker.task" },
};
const period = 100;
const encoder = new TextEncoder();

export type VisionDetector = keyof typeof detectors;

export function visionStream(
  detector: VisionDetector,
  signal: AbortSignal,
  firstFrame: Buffer,
  subscribe: (listener: CameraListener) => () => void,
) {
  let release = () => {};
  const body = new ReadableStream<Uint8Array>({
    start(controller) {
      if (signal.aborted) {
        controller.close();
        return;
      }

      const { env, script, model } = detectors[detector];
      const worker = spawn(join(vision, env, "bin/python"), [
        join(cameraScripts, script), join(vision, "models", model),
      ], { stdio: ["pipe", "pipe", "pipe"] });
      const samples = createInterface({ input: worker.stdout });
      let closed = false;
      let processing = false;
      let nextFrame = 0;
      let stderr = "";

      function send(line: string) {
        if (!closed && (controller.desiredSize ?? 0) > 0) {
          controller.enqueue(encoder.encode(`data: ${line}\n\n`));
        }
      }
      function close(error?: Error) {
        if (closed) return;
        if (error) console.error(`Visión (${detector})`, error.message, stderr);
        release();
        controller.close();
      }
      function offer(frame: Buffer) {
        const now = performance.now();
        if (closed || processing || now < nextFrame || worker.stdin.destroyed) return;
        processing = true;
        nextFrame = now + period;
        const header = Buffer.alloc(4);
        header.writeUInt32BE(frame.length);
        worker.stdin.write(Buffer.concat([header, frame]));
      }

      const timeout = setTimeout(() => close(new Error("No llegaron resultados del detector")), 5000);
      const abort = () => close();
      const unsubscribe = subscribe({ frame: offer, close: abort });
      release = () => {
        if (closed) return;
        closed = true;
        clearTimeout(timeout);
        unsubscribe();
        signal.removeEventListener("abort", abort);
        samples.close();
        worker.stdin.destroy();
        worker.kill("SIGTERM");
      };

      signal.addEventListener("abort", abort, { once: true });
      worker.stderr.on("data", (chunk: Buffer) => { stderr = (stderr + chunk.toString()).slice(-2048); });
      worker.once("error", close);
      worker.stdin.on("error", close);
      worker.once("close", () => close(new Error("El detector se cerró")));
      samples.on("line", (line) => {
        if (closed) return;
        processing = false;
        timeout.refresh();
        send(line);
      });
      offer(firstFrame);
    },
    cancel() { release(); },
  });
  return new Response(body, {
    headers: { "Content-Type": "text/event-stream; charset=utf-8", "Cache-Control": "no-store" },
  });
}
