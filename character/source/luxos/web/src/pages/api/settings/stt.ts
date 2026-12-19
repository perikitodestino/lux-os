import type { APIRoute } from "astro";
import { readFile, writeFile, rename, rm, access } from "node:fs/promises";
import { randomUUID } from "node:crypto";
import { paths } from "../../../server/paths";

const file = paths.conversation + "/stt";
const root = paths.recognition + "/stt-v1/";
const resources = new Map([
  ["base", [paths.recognition + "/ggml-base.bin"]],
  ["q8", [root + "q8/ggml-base-q8_0.bin"]],
  ["hitz8", [root + "hitz8/ggml-model.bin"]],
  ["fast", [paths.inference + "/faster_whisper", ...["config.json","model.bin","tokenizer.json","vocabulary.txt"].map(f => root + "fast/" + f)]],
  ["surus", [paths.inference + "/sherpa_onnx", ...["tokens.txt","encoder.int8.onnx","decoder.int8.onnx","joiner.int8.onnx"].map(f => root + "surus/" + f)]],
]);

async function available() {
  const keys = await Promise.all([...resources].map(async ([name, files]) => {
    try { await Promise.all(files.map(f => access(f))); return name; }
    catch { return ""; }
  }));
  return keys.filter(Boolean);
}
const reply = (stt: string, models: string[]) =>
  Response.json({stt, models}, {headers: {"Cache-Control":"no-store"}});

export const GET: APIRoute = async () => {
  const name = await readFile(file, "utf8").catch(e => {
    if (e.code !== "ENOENT") throw e;
    return "base";
  });
  return reply(name.trim(), await available());
};

export const PATCH: APIRoute = async ({request,url}) => {
  const origin = request.headers.get("origin");
  if (!origin || !URL.canParse(origin) || new URL(origin).host !== (request.headers.get("host") ?? url.host))
    return new Response(null,{status:403});
  const name = (await request.json().catch(() => null))?.stt;
  if (!resources.has(name)) return new Response(null,{status:400});
  const models = await available();
  if (!models.includes(name)) return new Response(null,{status:503});
  const temp = file + "." + randomUUID();
  try {
    await writeFile(temp, name + "\n", {mode:0o600, flag:"wx"});
    await rename(temp, file);
    return reply(name, models);
  } finally { await rm(temp,{force:true}); }
};
