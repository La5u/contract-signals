// Find blacklist decisions missing from the cartels index in the other decision sections; download matches.
const fs = require('fs'), path = require('path');
const { firefox } = require('/tmp/procurement-browser/node_modules/playwright');
const OUT = path.join(process.env.HOME, '.cache/contract-signals/romania-cc');
const ROOT = 'https://www.consiliulconcurentei.ro/documente-oficiale/concurenta/decizii/';
const SECTIONS = ['directia-teritoriala', 'industrie-si-energie', 'servicii', 'bunuri-de-consum', 'cercetare', 'analiza-si-monitorizare'];
const MISSING = [['122','2024'],['127','2022'],['118','2022'],['119','2022'],['77','2021'],['71','2020'],['78','2019'],['75','2018'],['56','2018']];
const sleep = ms => new Promise(r => setTimeout(r, ms));
const settle = async page => { for (let i = 0; i < 30; i++) { await page.waitForTimeout(2000); const h = await page.content().catch(() => ''); if (h && !/Verifying your browser/.test(h) && /<body/i.test(h)) break; } await page.waitForLoadState('load').catch(() => {}); };
const hit = (t, h) => MISSING.some(([n, y]) => new RegExp(`(?:^|\\D)${n}(?:\\D{1,6})(?:din\\D{0,3})?${y}|${y}\\D{0,3}${n}(?:\\D|$)`).test(`${t} ${decodeURIComponent(h.split('/').pop())}`));
(async () => {
  const browser = await firefox.launch({ headless: true });
  const page = await browser.newPage();
  const found = {};
  for (const s of SECTIONS) {
    for (let p = 1; p <= 40; p++) {
      const url = `${ROOT}${s}/${p > 1 ? `page/${p}/` : ''}`;
      const r = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 90000 }); await settle(page);
      const links = await page.$$eval('a', as => as.filter(a => /\.pdf/i.test(a.href)).map(a => [a.textContent.replace(/\s+/g, ' ').trim(), a.href]));
      for (const [t, h] of links) if (hit(t, h)) found[h] = `${s}: ${t}`;
      const next = await page.$$eval('a', (as, n) => as.some(a => a.href.includes(`/page/${n}/`)), p + 1);
      console.log(s, p, links.length, 'pdfs, matches so far', Object.keys(found).length);
      await sleep(4000);
      if (!next || !links.length) break;
    }
  }
  fs.writeFileSync(path.join(OUT, 'sections-found.json'), JSON.stringify(found, null, 1));
  for (const h of Object.keys(found)) {
    const file = path.join(OUT, 'pdf', decodeURIComponent(h.split('/').pop()));
    if (fs.existsSync(file)) continue;
    const r = await page.request.get(h, { timeout: 120000 }); const b = await r.body();
    if (r.status() === 200 && b.slice(0, 4).toString() === '%PDF') { fs.writeFileSync(file, b); console.log('saved', path.basename(file)); }
    else console.log('not a pdf', r.status(), h);
    await sleep(5000);
  }
  console.log('done', Object.keys(found).length);
  await browser.close();
})().catch(e => { console.error('ERR', e.message); process.exit(1); });
