'use strict';
const assert = require('node:assert/strict');
const {chromium} = require(process.env.PLAYWRIGHT_PATH || '/tmp/procurement-browser/node_modules/playwright');
const {once} = require('node:events');
const fs = require('node:fs');
const path = require('node:path');
const {start} = require('../tools/korea-pilot.cjs');
const {createHash} = require('node:crypto');

async function test() {
  const dir = fs.mkdtempSync(path.join(require('node:os').tmpdir(),'pilot-'));
  let browser, server;
  try {
    const write = (name,data)=>fs.writeFileSync(path.join(dir,name),typeof data==='string'?data:JSON.stringify(data));
    const notice = 'R25TEST00001';
    const bucket = (createHash('sha256').update(notice).digest().readUInt16BE() >> 3).toString(16).padStart(4,'0');
    fs.mkdirSync(path.join(dir,'tb'));
    fs.mkdirSync(path.join(dir,'s'));
    const record = JSON.stringify({notice,versions:[],opening:[{columns:['bidder'],bids:[['1118111111'],['2228122222']]}]});
    write('tb/'+bucket+'.idx',notice+'\t1\t'+record.length+'\n');
    write('tb/'+bucket+'.txt',' '+record);
    write('meta.json',{v:1,built:'2026-01-02T00:00:00Z',shards:1,contracts:2,columns:['contractNo','name','date','latestAmount','supplier','supplierKind','method','demand','legalRef','checks','noticeNo','supplierBizrno','joint'],methods:['Open'],supplierKinds:['corporation'],businessTypes:[],linkKinds:[],link:''});
    write('buyers.json',[['A','Test institution','',2,0]]);
    const top = {v:1,count:2,limit:2,demand:['Test'],legal:['Test'],buyers:{A:[['A1','Test record','2025-01-01',100,'Example',0,0,0,0,null,notice,'1118111111',0],
      ['A2','Other record','2025-01-02',150,'Other firm',0,0,0,0,null,null,'2228122222',0]]}};
    write('top.json',top);
    assert.throws(()=>start(dir),/ENOENT/);
    write('s/0000.json',top);
    server = start(dir);
    await once(server,'listening');
    const base = 'http://127.0.0.1:'+server.address().port;
    for (const file of ['data/private/individuals.json','.git/config','korea-site/tb/'+bucket+'.idx','HANDOFF.md']) {
      assert.equal((await fetch(base+'/'+file)).status,404);
    }
    assert.equal((await fetch(base,{headers:{Origin:'https://example.org'}})).status,403);
    assert.equal((await fetch(base,{method:'POST'})).status,405);
    assert.equal((await fetch(base+'/korea-site/t/'+notice+'.json')).status,200);
    const member = require('node:zlib').gzipSync(record);
    fs.writeFileSync(path.join(dir,'tb',bucket+'.bin'),member);
    write('tb/'+bucket+'.idx',[notice,0,member.length,0,Buffer.byteLength(record)].join('\t')+'\n');
    assert.equal(await (await fetch(base+'/korea-site/t/'+notice+'.json')).text(),record);
    browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH || (fs.existsSync('/usr/bin/chromium')?'/usr/bin/chromium':undefined),headless:true,args:['--no-sandbox']});
    const page = await browser.newPage();
    page.setDefaultTimeout(10000);
    const errors = [];
    page.on('pageerror',e=>errors.push(e.message));
    page.on('request',req=>{
      if (!req.url().startsWith(base+'/') || /private|sensitive/.test(req.url())) errors.push(req.url());
    });
    const response = await page.goto(base+'/?lang=en');
    assert.match(response.headers()['content-security-policy'],/connect-src 'self';/);
    assert.equal(response.headers()['cache-control'],'no-store');
    await page.locator('.row-toggle').first().waitFor();
    await page.emulateMedia({colorScheme:'dark'});
    await page.locator('#toggle-theme').waitFor();
    const ratios = await page.evaluate(()=>{
      const luminance = css => {
        const [r,g,b] = css.match(/\d+/g).map(channel=>{
          const x = Number(channel)/255;
          return x <= 0.04045 ? x/12.92 : ((x+0.055)/1.055)**2.4;
        });
        return .2126*r + .7152*g + .0722*b;
      };
      const bg = luminance(getComputedStyle(document.body).backgroundColor);
      return ['.row-toggle','#status','footer a'].map(selector=>
        (luminance(getComputedStyle(document.querySelector(selector)).color)+.05)/(bg+.05));
    });
    console.log('Dark text contrast on page background',ratios);
    assert(ratios[0]>=12 && ratios.every(r=>r>=8));
    assert.equal(await page.locator('#country option').count(),1);
    assert(await page.locator('#open-import').isHidden());
    await page.fill('#search','Test record');
    await page.locator('.row-toggle').first().click();
    assert.equal(new URL(page.url()).hash,'');
    assert.equal(await page.locator('#detail-review-note, #manage-notes').count(),0);
    assert(await page.locator('#copy-search').isHidden());
    await page.locator('#detail-panel .profile-link').last().click();
    const profile = page.locator('#profile-panel');
    await profile.getByText('Other suppliers with the same buyers').click();
    await profile.getByText(/Other firm · 2228122222/).click();
    await profile.getByText(/Example × 1/).click();
    await profile.getByText(/A2 · Other record/).waitFor();
    await profile.getByText(/Bidders in this supplier/).click();
    await profile.getByText(/Load public notices/).click();
    await profile.locator('.kr-edge').getByText('2228122222 · 1').waitFor();
    await profile.getByText(/A1 · Test record/).click();
    await page.getByText('Bidders & notice documents').click();
    await page.locator('#detail-panel').getByText(/Load public notices/).click();
    await page.locator('#detail-panel').getByText('Loaded 1 / 1').waitFor();
    await page.getByText('Add to investigation').click();
    const dialog = page.locator('#case-dialog');
    await dialog.getByPlaceholder('New investigation name').fill('sensitive');
    await dialog.getByText('Create',{exact:true}).click();
    await dialog.getByText('Add here').click();
    await dialog.locator('textarea').first().fill('sensitive notes');
    assert.equal(await dialog.getByText(/plaintext/).count(),0);
    assert.doesNotMatch(await page.evaluate(()=>JSON.stringify([localStorage,sessionStorage])),/sensitive|contract-signals-review/);
    await dialog.getByText('Save or open encrypted file').click();
    await dialog.locator('[type=password]').fill('synthetic test password');
    const download = page.waitForEvent('download');
    await dialog.getByText('Save encrypted copy').click();
    assert(!fs.readFileSync(await (await download).path()).includes('sensitive'));
    await page.goto(base+'/?lang=ko');
    await page.locator('.row-toggle').first().waitFor();
    assert.equal(await page.locator('#cases').textContent(),'조사');
    assert.deepEqual(errors,[]);
    console.log('KONEPS local pilot, notice lookup, isolated notes, Korean and English passed.');
  } finally {
    await browser?.close();
    server?.close();
    fs.rmSync(dir,{recursive:true,force:true});
  }
}
test().catch(error=>{console.error(error);process.exitCode=1;});
