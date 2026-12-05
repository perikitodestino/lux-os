import { history } from '../../lib/store.mjs';

export const prerender = false;
const DAY = 24 * 60 * 60_000;

export function GET({ url }) {
  const until = Number(url.searchParams.get('until') ?? Date.now());
  const since = Number(url.searchParams.get('since') ?? until - DAY);
  if (!Number.isSafeInteger(since) || !Number.isSafeInteger(until) || since < 0 || until <= since || until - since > 7 * DAY) {
    return Response.json({ error: 'Intervalo inválido' }, { status: 400 });
  }
  return Response.json(history(since, until), { headers: { 'Cache-Control': 'no-store' } });
}
