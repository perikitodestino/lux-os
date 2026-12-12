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
  if (!change || typeof change !== "object" || Object.keys(change).length !== 1) {
    return failure("Envía un solo ajuste de volumen o silencio.", 400);
  }
  const { volume, muted, delta, toggleMute } = change;
  try {
    if (Number.isInteger(volume) && volume >= 0 && volume <= 100) {
      return Response.json(await controlVolume({ volume }), { headers });
    }
    if (typeof muted === "boolean") return Response.json(await controlVolume({ muted }), { headers });
    if (Number.isInteger(delta) && delta !== 0 && Math.abs(delta) <= 100) {
      return Response.json(await controlVolume({ delta }), { headers });
    }
    if (toggleMute === true) return Response.json(await controlVolume({ toggleMute }), { headers });
    return failure("El ajuste de volumen o silencio no es válido.", 400);
  } catch {
    return failure("No se pudo ajustar la salida de audio de Lux.", 503);
  }
};
