// List every decision PDF (title + link) in the Council's decision sections; no downloads.
const fs = require('fs'), path = require('path');
const { firefox } = require('/tmp/procurement-browser/node_modules/playwright');
const OUT = path.join(process.env.HOME, '.cache/contract-signals/romania-cc');
const ROOT = 'https://www.consiliulconcurentei.ro/documente-oficiale/concurenta/decizii/';
const SECTIONS = ['directia-teritoriala', 'serviciul-carteluri', 'industrie-si-energie', 'servicii', 'bunuri-de-consum', 'cercetare', 'analiza-si-monitorizare', 'investitii-straine'];
const settle = async page => { for (let i = 0; i < 30; i++) { await page.waitForTimeout(2000); const h = await page.content().catch(() => ''); if (h && !/Verifying your browser/.test(h) && /<body/i.test(h)) break; } await page.waitForLoadState('load').catch(() => {}); };
(async () => {
  const browser = await firefox.launch({ headless: true });
  const page = await browser.newPage();
  await page.goto('https://www.consiliulconcurentei.ro/', { waitUntil: 'domcontentloaded', timeout: 90000 }); await settle(page);
  const all = {};
  for (const s of SECTIONS) {
    for (let p = 1; p <= 60; p++) {
      await page.goto(`${ROOT}${s}/${p > 1 ? `page/${p}/` : ''}`, { waitUntil: 'domcontentloaded', timeout: 90000 }); await settle(page);
      const links = await page.$$eval('a', as => as.filter(a => /\.pdf/i.test(a.href)).map(a => [a.textContent.replace(/\s+/g, ' ').trim(), a.href]));
      for (const [t, h] of links) if (t.length > (all[h]?.title || '').length) all[h] = { section: s, title: t };
      const next = await page.$$eval('a', (as, n) => as.some(a => a.href.includes(`/page/${n}/`)), p + 1);
      console.log(s, p, links.length);
      await page.waitForTimeout(3000);
      if (!next || !links.length) break;
    }
  }
  fs.writeFileSync(path.join(OUT, 'all-decisions.json'), JSON.stringify(all, null, 1));
  console.log('done', Object.keys(all).length);
  await browser.close();
})().catch(e => { console.error('ERR', e.message); process.exit(1); });
