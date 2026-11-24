// GET /t/<bidNtceNo>.json: one Korean tender (notice versions, bid opening, linked contracts) written by
// tools/build-korea-tender-files.py into 8,192 buckets (first 13 bits of SHA-256(notice)): tb/<xxxx>.idx holds
// "<notice>\t<offset>\t<length>" lines, tb/<xxxx>.txt the JSON records. The Function searches the small index and
// fetches only the record's byte range, so CPU stays far under the free plan's 10 ms whatever the bucket size.
// Public, no key: for investigators and AI readers that cannot use KONEPS or data.go.kr (owner 2026-11-17).
export async function onRequestGet({ params, request, env }) {
  const id = String(params.id || '').replace(/\.json$/i, '').trim().toUpperCase();
  const headers = { 'content-type': 'application/json; charset=utf-8', 'access-control-allow-origin': '*',
    'x-robots-tag': 'noindex', 'cache-control': 'public, max-age=86400' };
  const fail = (status, body) => new Response(JSON.stringify(body), { status, headers });
  if (!/^[A-Z0-9]{8,20}$/.test(id)) return fail(400, { error: 'expected a notice number (bidNtceNo), e.g. R25BK01044145' });
  const h = new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(id)));
  const bucket = (((h[0] << 8) | h[1]) >> 3).toString(16).padStart(4, '0');
  const idx = await env.ASSETS.fetch(new URL(`/tb/${bucket}.idx`, request.url));
  if (!idx.ok) return fail(502, { error: `bucket ${bucket} unavailable` });
  const text = '\n' + await idx.text();
  const at = text.indexOf(`\n${id}\t`);
  if (at < 0) return fail(404, { error: `notice ${id} not in the published window (notices from 2024-09-01)`, help: 'https://contracts.lasu.dev/koneps-research.html' });
  const end = text.indexOf('\n', at + 1);
  const [, offset, length] = text.slice(at + 1, end < 0 ? undefined : end).split('\t').map(Number);
  const res = await env.ASSETS.fetch(new URL(`/tb/${bucket}.txt`, request.url),
    { headers: { range: `bytes=${offset}-${offset + length - 1}` } });
  if (!res.ok) return fail(502, { error: `bucket ${bucket} unavailable` });
  if (res.status === 206) return new Response(res.body, { headers });
  return new Response((await res.arrayBuffer()).slice(offset, offset + length), { headers });  // no range support
}
