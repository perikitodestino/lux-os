import { readFile } from "node:fs/promises";
import { join } from "node:path";
import type { APIRoute } from "astro";

export const GET: APIRoute = async () => {
  type Reading = { state: string; timestamp?: number };
  let bmp: Reading = { state: "offline" };
  let dht: Reading = { state: "offline" };
  if (process.env.XDG_RUNTIME_DIR) {
    try {
      const file = join(process.env.XDG_RUNTIME_DIR, "lux-bmp180", "latest.json");
      const { dht11, ...sample } = JSON.parse(await readFile(file, "utf8"));
      const now = Date.now();
      if (now - sample.timestamp < 2500) bmp = sample;
      if (dht11 && now - dht11.timestamp < 6000) dht = dht11;
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code !== "ENOENT") throw error;
    }
  }
  return Response.json({ ...bmp, dht11: dht }, { headers: { "Cache-Control": "no-store" } });
};
