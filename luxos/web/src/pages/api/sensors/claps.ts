import type { APIRoute } from "astro";
import { createConnection } from "node:net";
import { join } from "node:path";

const headers = { "Cache-Control": "no-store" };

async function send(command: unknown) {
  const runtime = process.env.XDG_RUNTIME_DIR ?? "/run/user/" + process.getuid?.();
  try {
    const data = await new Promise<string>((resolve, reject) => {
      const socket = createConnection(join(runtime, "lux-claps.sock"));
      let response = "";
      socket.setEncoding("utf8");
      socket.setTimeout(1500, () => socket.destroy(new Error("Timeout")));
      socket.once("error", reject);
      socket.once("connect", () => socket.write(JSON.stringify(command) + "\n"));
      socket.on("data", chunk => { response += chunk; });
      socket.once("end", () => resolve(response));
    });
    const status = JSON.parse(data);
    return Response.json(status, { headers, status: status.error ? 400 : 200 });
  } catch {
    return Response.json({ error: "Detector sin conexión" }, { headers, status: 503 });
  }
}

export const GET: APIRoute = () => send("status");

export const PATCH: APIRoute = async ({ request, url }) => {
  const host = request.headers.get("Host") ?? url.host;
  if (request.headers.get("Origin") !== url.protocol + "//" + host) {
    return new Response(null, { status: 403, headers });
  }
  if (request.headers.get("Content-Type")?.split(";")[0] !== "application/json") {
    return new Response(null, { status: 415, headers });
  }
  const command = await request.json().catch(() => null);
  if (!command || typeof command !== "object" || Array.isArray(command)) {
    return new Response(null, { status: 400, headers });
  }
  return send(command);
};
