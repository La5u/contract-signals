const assert = require('node:assert/strict');
const fs = require('node:fs');
const { gzipSync } = require('node:zlib');
const path = require('node:path');
(async () => {
  const { onRequestGet } = await import('../tools/korea-pages/functions/t/[id].js');
  async function check(id, files, ranges, expected, status = 200) {
    const env = { ASSETS: { async fetch(url, opts) {
      const file = files[path.basename(url.pathname)];
      if (!file) return new Response(null, {status:404});
      if (!ranges || !opts) return new Response(file);
      const [a,b] = opts.headers.range.slice(6).split('-').map(Number);
      return new Response(file.subarray(a,b+1), {status:206});
    } } };
    const res = await onRequestGet({env, params:{id:id+'.json'}, request:{url:'https://test.invalid/'}});
    assert.equal(res.status,status);
    if (status===200) assert.deepEqual(Buffer.from(await res.arrayBuffer()),expected);
  }
  const id='R25BK01044145', raw=Buffer.from(JSON.stringify({notice:id, text:'한'.repeat(24000)}));
  const prefix=Buffer.from('앞\n'), member=gzipSync(Buffer.concat([prefix,raw])), head=gzipSync('unused');
  const bucket=(require('node:crypto').createHash('sha256').update(id).digest().readUInt16BE()>>3).toString(16).padStart(4,'0');
  for(const ranges of [true,false]){
    const files={ [bucket+'.idx']:`${id}\t${head.length}\t${member.length}\t${prefix.length}\t${raw.length}\n`, [bucket+'.bin']:Buffer.concat([head,member,head]) };
    await check(id,files,ranges,raw);
    await check(id,{...files,[bucket+'.bin']:head},ranges,null,502);
    await check(id,{[bucket+'.idx']:`${id}\t1\t${raw.length}\n`,[bucket+'.txt']:Buffer.concat([Buffer.from(' '),raw])},ranges,raw);
  }
  if(process.argv[2]){
    const folder=process.argv[2];
    for(let i=0;i<8192;i+=79){
      const k=i.toString(16).padStart(4,'0');
      const idx=fs.readFileSync(path.join(folder,k+'.idx'),'utf8');
      const [id,offset,n,start,len]=idx.trim().split('\n').at(-1).split('\t');
      const bin=fs.readFileSync(path.join(folder,k+'.bin'));
      const expected=require('node:zlib').gunzipSync(bin.subarray(+offset,+offset + +n)).subarray(+start,+start + +len);
      await check(id,{[k+'.idx']:idx,[k+'.bin']:bin},i%2,expected);
    }
  }
  console.log('Tender records: legacy, gzip, byte ranges, fallback and truncation passed.');
})().catch(err=>{console.error(err);process.exitCode=1;});
