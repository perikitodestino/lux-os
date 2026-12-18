import type { APIRoute } from "astro";
import { action, renew, serialize, status, upload } from "../../server/player";
import { testing } from "../../server/mixer";

const reply = async () => Response.json(await status(), {headers: {"Cache-Control":"no-store"}});
export const GET: APIRoute = reply;
export const POST: APIRoute = async ({request,url}) => {
  const origin = request.headers.get("origin");
  if (!origin || !URL.canParse(origin) || new URL(origin).host !== (request.headers.get("host") ?? url.host)
    || request.headers.get("x-lux-player") !== "1") return new Response(null,{status:403});
  const command = url.searchParams.get("action") ?? "";
  const session = url.searchParams.get("session") ?? "";
  if (!/^[a-f0-9-]{36}$/i.test(session)) return new Response(null,{status:400});
  if (command === "keep") {
    renew(session);
    return new Response(null,{status:204});
  }
  if (command !== "stop" && testing()) return new Response("Para primero la prueba de altavoces.", {status:409});
  try {
    if (command === "upload") {
      const name = url.searchParams.get("name");
      if (!name || !/\.mp3$/i.test(name)) throw Error();
      await upload(request, name, session);
    } else if (["play","stop","pause"].includes(command)) {
      await serialize(async () => {
        if (command !== "stop" && testing()) throw Error();
        await action(command, session);
      });
    } else return new Response(null,{status:400});
    return reply();
  } catch {
    return new Response("No se pudo reproducir. Revisa el MP3 y la salida USB.", {status:422});
  }
};
