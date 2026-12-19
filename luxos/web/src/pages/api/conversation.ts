import type { APIRoute } from "astro";
import { createConnection } from "node:net";
import { join } from "node:path";

import type { VoiceAction, VoiceStatus } from "../../lib/conversation";
import { controlConversation } from "../../server/conversation";

const headers = { "Cache-Control": "no-store" };
const clientPattern = /^[0-9a-f]{32}$/;
const actions = new Set(["start", "finish", "cancel", "keep"]);

function requestVoice(action: VoiceAction, client: string, mode?: string, generation?: string): Promise<VoiceStatus> {
  const runtime = process.env.XDG_RUNTIME_DIR ?? `/run/user/${process.getuid?.()}`;
  return new Promise((resolve, reject) => {
    const socket = createConnection(join(runtime, "lux-voice", "control.sock"));
    let response = "";
    socket.setEncoding("utf8");
    socket.setTimeout(4000, () => socket.destroy(new Error("Voice command timed out")));
    socket.once("error", reject);
    socket.once("end", () => reject(new Error("Voice service closed the connection")));
    socket.once("connect", () => socket.write(JSON.stringify([action, client, mode, generation]) + "\n"));
    socket.on("data", (chunk: string) => {
      response += chunk;
      if (!response.endsWith("\n")) return;
      try {
        resolve(JSON.parse(response));
      } catch (error) {
        reject(error);
      } finally {
        socket.destroy();
      }
    });
  });
}

export const GET: APIRoute = async ({ url }) => {
  const client = url.searchParams.get("client") ?? "";
  if (!clientPattern.test(client)) return new Response(null, { status: 400, headers });
  try {
    return Response.json(await requestVoice("status", client), { headers });
  } catch {
    const preference = await controlConversation().catch(() => null);
    const state = preference?.enabled === false ? "off" : "unavailable";
    return Response.json({ mode: preference?.mode, state, owned: false, error: null }, { headers });
  }
};

export const POST: APIRoute = async ({ request, url }) => {
  const host = request.headers.get("Host") ?? url.host;
  if (request.headers.get("Origin") !== `${url.protocol}//${host}`) {
    return new Response(null, { status: 403, headers });
  }
  if (request.headers.get("Content-Type")?.split(";")[0] !== "application/json") {
    return new Response(null, { status: 415, headers });
  }
  const body = await request.json().catch(() => null);
  if (typeof body?.client !== "string" || !clientPattern.test(body.client) || !actions.has(body?.action) || !["classic","live"].includes(body.mode) || !clientPattern.test(body.generation ?? "")) {
    return new Response(null, { status: 400, headers });
  }
  try {
    return Response.json(await requestVoice(body.action, body.client, body.mode, body.generation), { headers });
  } catch {
    return Response.json({ error: "El servicio de voz no está disponible." }, { status: 503, headers });
  }
};
