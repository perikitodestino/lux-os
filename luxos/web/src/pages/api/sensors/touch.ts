import type { APIRoute } from "astro";
import { watch, type FSWatcher } from "node:fs";
import { readFile } from "node:fs/promises";
import { join } from "node:path";

// A watch on the directory follows the atomic replacements made by the USB reader.
// Each snapshot includes a counter so coalesced press/release events retain the tap.
export const GET: APIRoute = ({ request }) => {
  const directory = join(process.env.XDG_RUNTIME_DIR ?? "/run/user/" + process.getuid?.(), "lux-bmp180");
  const file = join(directory, "touch.json");
  const encoder = new TextEncoder();
  let cleanup = () => {};

  const body = new ReadableStream<Uint8Array>({
    start(controller) {
      let watcher: FSWatcher | undefined;
      let lastSent = 0;
      let closed = false;

      function send(data: string) {
        if (!closed) controller.enqueue(encoder.encode(`data: ${data}\n\n`));
      }

      async function refresh() {
        try {
          const content = await readFile(file, "utf8");
          const { timestamp } = JSON.parse(content);
          if (timestamp <= lastSent || Date.now() - timestamp > 1600) return;
          lastSent = timestamp;
          send(content);
        } catch {
          // A stopped bench reader removes its runtime directory.
        }
      }

      function reconnect() {
        if (closed) return;
        if (Date.now() - lastSent > 1600) send("null");
        if (!watcher) {
          try {
            watcher = watch(directory, (_, name) => {
              if (name === "touch.json") void refresh();
            });
            watcher.once("error", () => watcher?.close());
            watcher.once("close", () => { watcher = undefined; });
          } catch {
            // The game also works while the bench is unplugged.
          }
        } else if (Date.now() - lastSent > 1600) {
          watcher.close();
          watcher = undefined;
        }
        void refresh();
      }

      const timer = setInterval(reconnect, 1000);
      cleanup = () => {
        if (closed) return;
        closed = true;
        clearInterval(timer);
        watcher?.close();
        request.signal.removeEventListener("abort", cleanup);
      };
      request.signal.addEventListener("abort", cleanup, { once: true });
      if (request.signal.aborted) cleanup();
      else reconnect();
    },
    cancel() { cleanup(); },
  });
  return new Response(body, {
    headers: {
      "Content-Type": "text/event-stream; charset=utf-8",
      "Cache-Control": "no-store, no-transform",
      "X-Accel-Buffering": "no",
    },
  });
};
