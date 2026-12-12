import { readFile } from "node:fs/promises";
import { join } from "node:path";
import type { APIRoute } from "astro";

export const GET: APIRoute = async () => {
  let reading = { state: "offline" };
  if (process.env.XDG_RUNTIME_DIR) {
    try {
      const file = join(process.env.XDG_RUNTIME_DIR, "lux-bmp180", "latest.json");
      const sample = JSON.parse(await readFile(file, "utf8"));
      if (Date.now() - sample.timestamp < 2500) reading = sample;
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code !== "ENOENT") throw error;
    }
  }
  return Response.json(reading, { headers: { "Cache-Control": "no-store" } });
};
