import type { APIRoute } from "astro";
import { readFile } from "node:fs/promises";
import { join } from "node:path";

export const GET: APIRoute = async () => {
  const directory = process.env.XDG_RUNTIME_DIR ?? "/run/user/" + process.getuid?.();
  let sample = null;
  try {
    const data = JSON.parse(await readFile(join(directory, "lux-sound", "sound.json"), "utf8"));
    if (Date.now() - data.timestamp < 1500) sample = data;
  } catch {
    // The test reader is optional.
  }
  return Response.json(sample, { headers: { "Cache-Control": "no-store" } });
};
