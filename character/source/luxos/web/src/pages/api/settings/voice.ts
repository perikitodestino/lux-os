import type { APIRoute } from "astro";
import { readFile, writeFile, rename, rm, mkdir, access } from "node:fs/promises";
import { homedir } from "node:os";
import { randomUUID } from "node:crypto";

const dir = homedir() + "/.config/lux-os";
const path = dir + "/classic-voice";
const voices = ["es_ES-sharvard-medium", "es_ES-carlfm-x_low"];
const reply = (voice: string) => Response.json({voice}, {headers: {"Cache-Control":"no-store"}});

export const GET: APIRoute = async () => {
  const voice = await readFile(path, "utf8").catch(error => {
    if (error.code !== "ENOENT") throw error;
    return voices[0];
  });
  return reply(voices.includes(voice.trim()) ? voice.trim() : voices[0]);
};

export const PATCH: APIRoute = async ({request,url}) => {
  const origin = request.headers.get("origin");
  if (!origin || !URL.canParse(origin) || new URL(origin).host !== (request.headers.get("host") ?? url.host))
    return new Response(null,{status:403});
  const body = await request.json().catch(()=>null);
  if (!voices.includes(body?.voice)) return new Response(null,{status:400});
  const temp = path + "." + randomUUID();
  try {
    const model = homedir() + "/.local/share/lux-tts/voices/" + body.voice + ".onnx";
    await Promise.all([access(model),access(model+".json")]);
    await mkdir(dir,{recursive:true});
    await writeFile(temp,body.voice+"\n",{mode:0o600});
    await rename(temp,path);
    return reply(body.voice);
  } catch {
    return new Response(null,{status:503});
  } finally { await rm(temp,{force:true}); }
};
