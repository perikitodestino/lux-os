import { readFile } from "node:fs/promises";
import { join } from "node:path";
import type { APIRoute } from "astro";

export const GET: APIRoute = async () => {
  let reading = { state: "offline" };
  if (process.env.XDG_RUNTIME_DIR) {
    try {
      const path = join(process.env.XDG_RUNTIME_DIR, "lux-imu", "latest.json");
      const sample = JSON.parse(await readFile(path, "utf8"));
      if (Date.now() - sample.timestamp < 2500) reading = sample;
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code !== "ENOENT") throw error;
    }
  }
  return Response.json(reading, { headers: { "Cache-Control": "no-store" } });
};
