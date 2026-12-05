import { mkdirSync, watch } from 'node:fs';
import { dataDir, history, HISTORY_SIGNAL } from '../../lib/store.mjs';

export const prerender = false;
const DAY = 24 * 60 * 60_000;

export function GET({ request, url }) {
  const duration = Number(url.searchParams.get('duration') ?? DAY);
  const fixedEnd = url.searchParams.has('until') ? Number(url.searchParams.get('until')) : null;
  if (!Number.isSafeInteger(duration) || duration <= 0 || duration > 7 * DAY ||
      (fixedEnd !== null && (!Number.isSafeInteger(fixedEnd) || fixedEnd < duration))) {
    return Response.json({ error: 'Intervalo inválido' }, { status: 400 });
  }

  mkdirSync(dataDir, { recursive: true });
  const encoder = new TextEncoder();
  let cleanup;
  const stream = new ReadableStream({
    start(controller) {
      let pending;
      const send = text => controller.enqueue(encoder.encode(text));
      const publish = () => {
        try {
          const until = fixedEnd ?? Date.now();
          const since = until - duration;
          send(`data: ${JSON.stringify({ ...history(since, until), since, until })}\n\n`);
        } catch {
          close();
        }
      };
      const watcher = watch(dataDir, { persistent: false }, (_event, file) => {
        if (file && file !== HISTORY_SIGNAL) return;
        clearTimeout(pending);
        pending = setTimeout(publish, 30);
      });
      const heartbeat = setInterval(() => send(': conectado\n\n'), 20_000);

      function close() {
        cleanup();
        controller.close();
      }

      cleanup = () => {
        watcher.close();
        clearInterval(heartbeat);
        clearTimeout(pending);
        request.signal.removeEventListener('abort', close);
      };
      watcher.on('error', close);
      if (request.signal.aborted) {
        close();
        return;
      }
      request.signal.addEventListener('abort', close, { once: true });
      send('retry: 2000\n\n');
      publish();
    },
    cancel() {
      cleanup?.();
    },
  });
  return new Response(stream, {
    headers: {
      'Content-Type': 'text/event-stream; charset=utf-8',
      'Cache-Control': 'no-cache, no-transform',
    },
  });
}
