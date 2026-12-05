import type { APIRoute } from "astro";
import { controlVolume } from "../../../server/volume";

const headers = { "Cache-Control": "no-store" };

function failure(error: string, status: number) {
  return Response.json({ error }, { status, headers });
}

export const GET: APIRoute = async () => {
  try {
    return Response.json(await controlVolume(), { headers });
  } catch {
    return failure("La salida de audio de Lux no está disponible.", 503);
  }
};

export const PATCH: APIRoute = async ({ request, url }) => {
  const origin = request.headers.get("Origin");
  if (origin) {
    const source = URL.canParse(origin) ? new URL(origin) : null;
    const host = request.headers.get("Host") ?? url.host;
    if (!source || !["http:", "https:"].includes(source.protocol) || source.host !== host) {
      return failure("Origen no permitido.", 403);
    }
  }
  if (request.headers.get("Content-Type")?.split(";")[0] !== "application/json") {
    return failure("Se esperaba un ajuste en JSON.", 415);
  }
  const change = await request.json().catch(() => null);
  const volume = change?.volume;
  const muted = change?.muted;
  const hasVolume = Number.isInteger(volume) && volume >= 0 && volume <= 100 && muted === undefined;
  const hasMute = typeof muted === "boolean" && volume === undefined;
  if (!hasVolume && !hasMute) return failure("Envía un volumen del 0 al 100 o un estado de silencio.", 400);
  try {
    return Response.json(await controlVolume(hasVolume ? { volume } : { muted }), { headers });
  } catch {
    return failure("No se pudo ajustar la salida de audio de Lux.", 503);
  }
};
