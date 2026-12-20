'use strict';
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const context = vm.createContext({URL, TextEncoder, TextDecoder, Blob, crypto:require('node:crypto').webcrypto});
require('../tools/engine.cjs').load(context);
vm.runInContext(fs.readFileSync('investigate.js','utf8'), context);
const c = {id:'one', buyerId:'A', date:'2025-01-01', businessType:'공사', procedureMethod:'open', amount:100,
  dataFamily:'koneps', joint:false, buyer:'Test', supplier:'서울 회사', supplierIds:[{identifierType:'KR-BRN',id:'111-81-11111'}]};
const other = {...c, id:'two',amount:200};
assert.equal(context.koreaFirm(c),'1118111111');
assert.equal(context.koreaFirm({...c,joint:true}),null);
assert.equal(context.profileKey(c,'supplier'),context.profileKey({...c,buyerId:'B',cohortId:'B'},'supplier'));
assert.ok(context.searchText(c).includes('1118111111'));
assert.ok(context.searchText(c).includes(context.normalize('서울회사')));
const peer = {...other, supplierIds:[{identifierType:'KR-BRN',id:'2228122222'}]};
const shared = context.koreaSharedBuyers([c,peer,{...peer,buyerId:'B'}, {...peer,buyerId:'C'},
  {...peer,joint:true}, {...peer,supplierIds:[]}, {...peer,supplierIds:[{identifierType:'KR-BRN',id:'3338133333'}]}],
  new Set(['A','B']), context.koreaFirm(c));
assert.equal(shared.length,2);
assert.equal(shared[0].id,'2228122222');
assert.equal(shared[0].count,2);
assert.deepEqual([...shared[0].buyers.keys()],['A','B']);
const peers = context.koreaPeers(c,[c,other,...[{date:'2024-01-01'},{amount:201},{amount:49},{firstChangeOnly:true},{buyerId:'B'},{procedureMethod:null},{businessType:null}].map(delta=>({...other,...delta}))]);
assert.equal(peers.length,1);
assert.equal(context.koreaMedian([null,...Array(9).fill(1)]).value,null);
assert.equal(context.koreaMedian([null,...Array(5).fill(1),...Array(5).fill(2)]).value,1.5);
assert.equal(context.koreaFirm({...c,joint:null}),null);
const a='1118111111', b='individual #abcdef012345';
const openings = context.koreaOpenings({notice:'N1',opening:[[a,b,b,null,'0000000000','11-18111111','bad'],['2228122222','3338133333'],['111-81-11111',b]].map(ids=>({columns:['bidder'],bids:ids.map(id=>[id])}))});
assert.deepEqual(openings[0].bids.map(row=>row.bidder),[a,b,b,null,null,null,null]);
assert.equal(openings[2].bids[0].bidder,a);
const links = context.koreaNeighbours([...openings,{...openings[0],notice:'N2'}],a);
assert.equal(links.length,1);
assert.equal(links[0][0],b);
assert.equal(links[0][1].size,2);
(async()=>{
 const data={version:1,name:'private test',records:[]};
 const bytes=await (await context.caseFile('long passphrase',data)).arrayBuffer();
 assert.ok(!Buffer.from(bytes).includes('private test'));
 assert.equal((await context.caseFile('long passphrase',bytes,true)).name,data.name);
 await assert.rejects(context.caseFile('wrong password',bytes,true));
 console.log('Korea profile identifiers, search, comparisons, co-bidding and case round-trip passed');
})().catch(err=>{console.error(err);process.exitCode=1;});
