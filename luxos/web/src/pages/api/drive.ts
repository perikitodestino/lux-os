import type { APIRoute } from "astro";
import { readFile } from "node:fs/promises";
import { join } from "node:path";

export const GET: APIRoute = async () => {
  let reading = { link: "offline" };
  try {
    const file = join(process.env.XDG_RUNTIME_DIR ?? "/run/user/" + process.getuid?.(), "lux-drive", "latest.json");
    const sample = JSON.parse(await readFile(file, "utf8"));
    if (Date.now() - sample.timestamp < 750) reading = sample;
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code !== "ENOENT") throw error;
  }
  return Response.json(reading, { headers: { "Cache-Control": "no-store" } });
};
