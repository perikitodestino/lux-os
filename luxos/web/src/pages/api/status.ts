import type { APIRoute } from "astro";
import { getStatus } from "../../server/status";

export const GET: APIRoute = async () => Response.json(await getStatus(), {
  headers: { "Cache-Control": "no-store" },
});
