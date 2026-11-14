// List PDF links (and pagination) on Competition Council pages, one browser, serial, slow.
const { firefox } = require('/tmp/procurement-browser/node_modules/playwright');
const settle = async page => {
  for (let i = 0; i < 30; i++) {
    await page.waitForTimeout(2000);
    const html = await page.content().catch(() => '');
    if (html && !/Verifying your browser/.test(html) && /<body/i.test(html)) break;
  }
  await page.waitForLoadState('load').catch(() => {});
};
(async () => {
  const browser = await firefox.launch({ headless: true });
  const page = await browser.newPage();
  const out = {};
  for (const url of process.argv.slice(2)) {
    await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 90000 });
    await settle(page);
    const links = await page.$$eval('a', as => as.map(a => [a.textContent.replace(/\s+/g, ' ').trim().slice(0, 160), a.href]));
    out[url] = { text: (await page.evaluate(() => document.body.innerText)).slice(0, 4000),
                 pdfs: links.filter(([, h]) => /\.pdf/i.test(h)), pages: links.filter(([, h]) => /\/page\/\d+|paged=/.test(h)) };
    await page.waitForTimeout(3000);
  }
  console.log(JSON.stringify(out));
  await browser.close();
})().catch(e => { console.error('ERR', e.message); process.exit(1); });
