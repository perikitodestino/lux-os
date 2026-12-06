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
  if (typeof change?.enabled !== "boolean") return failure("Envía un estado de conversación.", 400);

  try {
    const state = await controlConversation(change.enabled);
    if (state.enabled !== change.enabled || state.running !== state.enabled) {
      return failure("El servicio todavía no está en el estado solicitado.", 503);
    }
    return Response.json(state, { headers });
  } catch {
    return failure("No se pudo aplicar el ajuste de conversación.", 503);
  }
};
