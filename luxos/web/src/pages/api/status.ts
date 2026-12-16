import type { APIRoute } from "astro";
import { getStatus } from "../../server/status";

export const GET: APIRoute = async ({ url }) => Response.json(await getStatus(!url.searchParams.has("audio")), {
  headers: { "Cache-Control": "no-store" },
});
