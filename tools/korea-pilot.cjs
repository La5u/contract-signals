// Single-workstation KONEPS pilot. Run with Node 22.13+ from a trusted checkout.
'use strict';
const fs = require('node:fs');
const http = require('node:http');
const path = require('node:path');
const {onRequestGet} = require('./korea-pages/functions/t/[id].js');
const root = path.resolve(__dirname, '..');
const assets = new Set(`index.html agency.css agency.js theme.js datasets.js prefetch.js import.js i18n.js i18n-ko.js i18n-es.js i18n-fr.js
  indicator-evidence.js dataset-metadata.js scoring.js checks-france.js checks-colombia.js checks-paraguay.js
  checks-national.js records.js views.js investigate.js script.js style.css favicon.svg
  doc.html doc.js privacy.html koneps-research.html docs/score-v3.md docs/indicators.md docs/data-sources.md
  data/dataset-metadata.json assets/korea-provinces.json assets/korea-districts.json`.split(/\s+/));
const types = {'.js':'text/javascript','.css':'text/css','.html':'text/html','.svg':'image/svg+xml','.json':'application/json','.md':'text/plain'};

function start(mirror = path.join(root,'korea-site')) {
  const meta = JSON.parse(fs.readFileSync(path.join(mirror,'meta.json')));
  if (meta.v !== 1 || !Number.isInteger(meta.shards) || meta.shards < 1 || meta.shards > 10000 ||
      !/^\d{4}-\d\d-\d\dT/.test(meta.built) || isNaN(Date.parse(meta.built))) throw Error('Invalid KONEPS release');
  for (const file of ['buyers.json','top.json',...Array.from({length:meta.shards},(_,i)=>'s/'+String(i).padStart(4,'0')+'.json')]) {
    if (!fs.statSync(path.join(mirror,file)).size) throw Error('Empty release file '+file);
  }
  // Adapt the production notice reader to local buckets. Never expose the buckets themselves.
  const env = {ASSETS:{async fetch(url, options) {
    if (!/^\/tb\/[0-9a-f]{4}\.(idx|bin|txt)$/.test(url.pathname)) throw Error();
    const file = await fs.promises.open(path.join(mirror,url.pathname),'r');
    try {
      if (!options) return new Response(await file.readFile());
      const [,a,b] = /^bytes=(\d+)-(\d+)$/.exec(options.headers.range);
      const size = Number(b)-Number(a)+1;
      if (size > (await file.stat()).size) throw Error();
      const bytes = Buffer.alloc(size);
      const {bytesRead} = await file.read(bytes,0,size,Number(a));
      return new Response(bytes.subarray(0,bytesRead),{status:206});
    } finally { await file.close(); }
  }}};
  const server = http.createServer(async (req,res)=>{
    const host = '127.0.0.1:'+server.address().port;
    const fail = status => { res.writeHead(status); res.end(); };
    res.setHeader('Cache-Control','no-store');
    res.setHeader('Referrer-Policy','no-referrer');
    res.setHeader('X-Content-Type-Options','nosniff');
    res.setHeader('Cross-Origin-Resource-Policy','same-origin');
    res.setHeader('Content-Security-Policy',"default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'");
    if (req.headers.host !== host || (req.headers.origin && req.headers.origin !== 'http://'+host) ||
        ['cross-site','same-site'].includes(req.headers['sec-fetch-site'])) return fail(403);
    if (req.method !== 'GET') return fail(405);
    try {
      const url = new URL(req.url,'http://'+host);
      const name = url.pathname.slice(1) || 'index.html';
      const notice = /^korea-site\/t\/([A-Z0-9]{8,20})\.json$/.exec(name);
      res.setHeader('Content-Type',(types[path.extname(name)] || 'text/plain')+'; charset=utf-8');
      if (notice) {
        const response = await onRequestGet({params:{id:notice[1]},request:{url:url.href},env});
        if (!response.ok) return fail(response.status);
        return res.end(Buffer.from(await response.arrayBuffer()));
      }
      const data = /^korea-site\/((?:meta|buyers|top|s\/\d{4})\.json)$/.exec(name);
      if (!data && !assets.has(name)) return fail(404);
      let bytes = await fs.promises.readFile(data ? path.join(mirror,data[1]) : path.join(root,name));
      if (name === 'index.html') {
        const html = bytes.toString().replace('<html lang="en">','<html lang="en" data-korea-pilot>')
          .replace('<main>',`<main><p data-no-i18n>Local KONEPS pilot · 로컬 검토용 · ${new Date(meta.built).toISOString().slice(0,10)} UTC · External links go online. 외부 링크는 인터넷에 연결됩니다.</p>`)
          .replace(/<p>Review marks and notes.*?<\/p>/,'<p data-no-i18n>Save investigations as encrypted files. 조사는 암호화 파일로 저장하세요.</p>')
          .replace(/<p><a href="us-census.html".*?<\/p>/,'');
        if (!html.includes('data-korea-pilot')) return fail(500);
        bytes = html;
      }
      res.end(bytes);
    } catch { fail(404); }
  });
  return server.listen(0,'127.0.0.1');
}
module.exports = {start};
if (require.main === module) {
  const server = start(process.argv[2]);
  server.once('listening',()=>console.log('Open http://127.0.0.1:'+server.address().port+'/?lang=ko · Ctrl+C to stop'));
}
