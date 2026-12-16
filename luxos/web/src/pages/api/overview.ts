import type { APIRoute } from "astro";
import { getOverview } from "../../server/system";

export const GET: APIRoute = async ({ url }) => {
  const overview = await getOverview();
  return Response.json(url.searchParams.has("summary") ? { ...overview, history: [] } : overview, {
    headers: { "Cache-Control": "no-store" },
  });
};
