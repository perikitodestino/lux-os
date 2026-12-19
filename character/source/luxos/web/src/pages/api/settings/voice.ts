import type { APIRoute } from "astro";
import { readFile, writeFile, rename, rm, mkdir, access } from "node:fs/promises";
import { paths } from "../../../server/paths";
import { randomUUID } from "node:crypto";

const dir = paths.conversation;
type Choices = Record<string, [string,string]>;
type Catalog = { voices: Choices; notices: Choices; files: Record<string,string[]> };
const piper: Choices = {
  "es_ES-sharvard-medium": ["Piper", "Sharvard"],
  "es_ES-carlfm-x_low": ["Piper", "CarlFM"],
};

async function settings() {
  const bundle: Catalog = await readFile(paths.synthesis+"/catalog.json","utf8").then(JSON.parse).catch(error => {
    if (error.code !== "ENOENT") throw error;
    return {voices:{}, notices:{}, files:{}};
  });
  const voices: Choices = {...piper, ...bundle.voices};
  const notices: Choices = {auto:["Automático","Piper"], ...bundle.notices};
  async function current(name:string, choices:Choices) {
    const key = await readFile(dir+"/"+name,"utf8").catch(error => {
      if (error.code !== "ENOENT") throw error;
      return "";
    });
    return Object.hasOwn(choices,key.trim()) ? key.trim() : Object.keys(choices)[0];
  }
  async function available(key:string) {
    if (key === "auto") return true;
    const model = paths.voices+"/"+key+".onnx";
    const files = Object.hasOwn(piper,key) ? [model,model+".json"] :
      [...(bundle.files[key.split("/")[0]] ?? []).map(name=>paths.synthesis+"/"+name), paths.speechRuntime+"/libs"];
    return Promise.all(files.map(name=>access(name))).then(()=>true,()=>false);
  }
  const keys = [...Object.keys(voices),...Object.keys(notices)];
  const ok = await Promise.all(keys.map(available));
  return {voice:await current("voice",voices), notice:await current("notice",notices),
    voices, notices, models:keys.filter((_,i)=>ok[i])};
}
const reply = async () => Response.json(await settings(), {headers: {"Cache-Control":"no-store"}});
export const GET: APIRoute = reply;

export const PATCH: APIRoute = async ({request,url}) => {
  const origin = request.headers.get("origin");
  if (!origin || !URL.canParse(origin) || new URL(origin).host !== (request.headers.get("host") ?? url.host))
    return new Response(null,{status:403});
  const body = await request.json().catch(()=>null);
  if (!body || typeof body !== "object" || Object.keys(body).length !== 1)
    return new Response(null,{status:400});
  const field = Object.keys(body)[0];
  if (field !== "notice" && field !== "voice") return new Response(null,{status:400});
  const key = body[field];
  const state = await settings();
  if (typeof key !== "string" || !Object.hasOwn(field === "voice" ? state.voices : state.notices,key))
    return new Response(null,{status:400});
  if (!state.models.includes(key)) return new Response(null,{status:503});
  const path = dir+"/"+field;
  const temp = path+"."+randomUUID();
  try {
    await mkdir(dir,{recursive:true});
    await writeFile(temp,key+"\n",{mode:0o600,flag:"wx"});
    await rename(temp,path);
    return await reply();
  } catch {
    return new Response(null,{status:503});
  } finally { await rm(temp,{force:true}); }
};
