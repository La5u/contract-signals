// Competition Council annual reports (court-activity statistics): homepage first (browser check), then the index.
const fs = require('fs'), path = require('path');
const { firefox } = require('/tmp/procurement-browser/node_modules/playwright');
const OUT = path.join(process.env.HOME, '.cache/contract-signals/romania-cc/reports');
const settle = async page => { for (let i = 0; i < 30; i++) { await page.waitForTimeout(2000); const h = await page.content().catch(() => ''); if (h && !/Verifying your browser/.test(h) && /<body/i.test(h)) break; } await page.waitForLoadState('load').catch(() => {}); };
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await firefox.launch({ headless: true });
  const page = await browser.newPage();
  await page.goto('https://www.consiliulconcurentei.ro/', { waitUntil: 'domcontentloaded', timeout: 90000 }); await settle(page);
  await page.waitForTimeout(3000);
  await page.goto('https://www.consiliulconcurentei.ro/documente-oficiale/rapoarte/rapoarte-anuale/', { waitUntil: 'domcontentloaded', timeout: 90000 }); await settle(page);
  const links = await page.$$eval('a', as => as.map(a => [a.textContent.replace(/\s+/g, ' ').trim(), a.href]).filter(([t, h]) => /\.pdf/i.test(h) || /raport-anual/i.test(h)));
  fs.writeFileSync(path.join(OUT, 'index.json'), JSON.stringify(links, null, 1));
  console.log(links.length, 'links'); links.slice(0, 25).forEach(l => console.log(' ', l[0].slice(0, 60), '|', l[1]));
  const pdfs = links.filter(([, h]) => /\.pdf/i.test(h) && /20(1[8-9]|2[0-6])/.test(h)).slice(0, 9);
  for (const [, h] of pdfs) {
    const file = path.join(OUT, decodeURIComponent(h.split('/').pop()));
    if (fs.existsSync(file)) continue;
    await page.waitForTimeout(5000);
    const r = await page.request.get(h, { timeout: 300000 }); const b = await r.body();
    if (r.status() === 200 && b.slice(0, 4).toString() === '%PDF') { fs.writeFileSync(file, b); console.log('saved', path.basename(file), b.length); }
    else console.log('not a pdf', r.status(), h);
  }
  await browser.close();
})().catch(e => { console.error('ERR', e.message); process.exit(1); });
