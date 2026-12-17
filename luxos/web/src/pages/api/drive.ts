import type { APIRoute } from "astro";
import { readFile, rename, writeFile, unlink } from "node:fs/promises";
import { join } from "node:path";
import { setTimeout as wait } from "node:timers/promises";

const dir = join(process.env.XDG_RUNTIME_DIR ?? "/run/user/" + process.getuid?.(), "lux-drive");
const headers = { "Cache-Control": "no-store" };

async function latest() {
  try {
    const sample = JSON.parse(await readFile(join(dir, "latest.json"), "utf8"));
    if (Date.now() - sample.timestamp < 750) return sample;
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code !== "ENOENT") throw error;
  }
  return { link: "offline" };
}

export const GET: APIRoute = async () => Response.json(await latest(), { headers });

let updating = false;
export const PATCH: APIRoute = async ({ request, url }) => {
  const origin = request.headers.get("Origin");
  if (origin && origin !== url.protocol + "//" + (request.headers.get("Host") ?? url.host))
    return new Response(null, { status: 403 });
  if (request.headers.get("Content-Type")?.split(";")[0] !== "application/json")
    return new Response(null, { status: 415 });
  const limit = (await request.json().catch(() => null))?.limit;
  if (!Number.isInteger(limit) || limit < 0 || limit > 100)
    return new Response(null, { status: 400 });
  if (updating) return new Response(null, { status: 409 });
  updating = true;
  const path = join(dir, "limit.json");
  try {
    if (!Number.isInteger((await latest()).limit)) return new Response(null, { status: 503 });
    const at = Date.now();
    await writeFile(path + ".tmp", JSON.stringify({ limit, at }), { mode: 0o600 });
    await rename(path + ".tmp", path);
    while (Date.now() - at < 2100) {
      await wait(50);
      const sample = await latest();
      if (sample.timestamp > at && sample.limit === limit) return Response.json(sample, { headers });
    }
    return new Response(null, { status: 504 });
  } finally {
    await unlink(path).catch(() => {});
    updating = false;
  }
};
