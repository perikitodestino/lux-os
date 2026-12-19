import type { APIRoute } from "astro";
import { controlConversation } from "../../../server/conversation";

const headers = { "Cache-Control": "no-store" };

function failure(error: string, status: number) {
  return Response.json({ error }, { status, headers });
}

export const GET: APIRoute = async () => {
  try {
    return Response.json(await controlConversation(), { headers });
  } catch {
    return failure("No se pudo consultar la conversación.", 503);
  }
};

export const PATCH: APIRoute = async ({ request, url }) => {
  const origin = request.headers.get("Origin");
  if (origin) {
    const host = request.headers.get("Host") ?? url.host;
    if (origin !== `${url.protocol}//${host}`) return failure("Origen no permitido.", 403);
  }
  if (request.headers.get("Content-Type")?.split(";")[0] !== "application/json") {
    return failure("Se esperaba un ajuste en JSON.", 415);
  }
  const change = await request.json().catch(() => null);
  if (!change || Object.keys(change).length !== 1) return failure("Envía un único ajuste.", 400);
  const pause = [1000, 1500, 1750, 2000, 3000, 4000, 5000].includes(change.pauseMs);
  const follow = [0, 5, 10, 15, 20, 30, 45, 60].includes(change.follow);
  const wake = ["on", "off", "test"].includes(change.wake);
  const enabled = typeof change?.enabled === "boolean" && change.mode === undefined;
  const mode = (change?.mode === "classic" || change?.mode === "live") && change.enabled === undefined;
  if (!pause && !follow && !wake && !enabled && !mode) return failure("Envía el encendido o el modo de conversación.", 400);

  try {
    const state = await controlConversation(pause ? { pauseMs: change.pauseMs } : follow ? { follow: change.follow } : wake ? { wake: change.wake } : enabled ? { enabled: change.enabled } : { mode: change.mode });
    if ((pause && state.pauseMs !== change.pauseMs) || (follow && state.follow !== change.follow) || (wake && state.wake !== change.wake) || (enabled && (state.enabled !== change.enabled || state.running !== state.enabled)) || (mode && state.mode !== change.mode)) {
      return failure("El servicio todavía no está en el estado solicitado.", 503);
    }
    return Response.json(state, { headers });
  } catch {
    return failure("No se pudo aplicar el ajuste de conversación.", 503);
  }
};
