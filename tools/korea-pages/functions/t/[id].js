// GET /t/<bidNtceNo>.json: one Korean tender (notice versions, bid opening, linked contracts) written by
// tools/build-korea-tender-files.py into 8,192 buckets (first 13 bits of SHA-256(notice)): tb/<xxxx>.idx holds
// notice, byte offset, length, then (for .bin) start and size inside one gzip member.
// Legacy .txt buckets use the first three columns only.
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
  const fields = text.slice(at + 1, end < 0 ? undefined : end).split('\t').slice(1).map(Number);
  const [offset, length, start, size] = fields;
  const packed = fields.length === 4;
  const invalid = () => fail(502, { error: 'invalid tender bucket' });
  if ((!packed && fields.length !== 2) || fields.some(n => !Number.isSafeInteger(n) || n < 0) || !length) return invalid();
  const res = await env.ASSETS.fetch(new URL(`/tb/${bucket}.${packed ? 'bin' : 'txt'}`, request.url),
    { headers: { range: `bytes=${offset}-${offset + length - 1}` } });
  if (![200, 206].includes(res.status)) return invalid();
  try {
    let bytes = new Uint8Array(await res.arrayBuffer());
    if (res.status === 200) bytes = bytes.subarray(offset, offset + length);
    if (bytes.length !== length) return invalid();
    if (packed) {
      const stream = new Response(bytes).body.pipeThrough(new DecompressionStream('gzip'));
      bytes = new Uint8Array(await new Response(stream).arrayBuffer()).subarray(start, start + size);
      if (bytes.length !== size) return invalid();
    }
    if (JSON.parse(new TextDecoder().decode(bytes)).notice !== id) return invalid();
    return new Response(bytes, { headers });
  } catch { return invalid(); }
}
