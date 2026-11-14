const { firefox } = require('/tmp/procurement-browser/node_modules/playwright');
(async () => {
  const browser = await firefox.launch({ headless: true });
  const page = await browser.newPage();
  await page.goto(process.argv[2], { waitUntil: 'domcontentloaded', timeout: 90000 });
  for (let i = 0; i < 30; i++) {
    await page.waitForTimeout(2000);
    const html = await page.content().catch(() => '');
    if (html && !/Verifying your browser/.test(html) && /<body/i.test(html)) break;
  }
  await page.waitForLoadState('load').catch(() => {});
  const txt = await page.evaluate(() => document.body ? document.body.innerText : '(no body)');
  console.log('title', await page.title(), '| url', page.url());
  console.log(txt.slice(0, 500).replace(/\s+/g, ' '));
  const links = await page.$$eval('a', as => as.map(a => [a.textContent.trim().slice(0, 80), a.href]));
  console.log('links', links.length);
  console.log(JSON.stringify(links.filter(([t, h]) => /raport|anual/i.test(t + h)).slice(0, 40)));
  await browser.close();
})().catch(e => { console.error('ERR', e.message); process.exit(1); });
