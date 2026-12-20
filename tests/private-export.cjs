// Synthetic localhost identity, including a spreadsheet formula prefix.
const assert = require('node:assert/strict');
const vm = require('node:vm');
const ctx = require('../tools/engine.cjs').load(vm.createContext({ URL }));
const run = (fn, ...args) => { ctx.args = args; return vm.runInContext(`${fn}(...args)`, ctx); };
const code = 'individual #0123456789ab';
const letters = vm.runInContext('KR_CHECK_ORDER', ctx);
const record = signals => ({
  id: 'koneps-test', dataFamily: 'koneps', country: 'KOR', buyer: 'buyer',
  supplier: code, supplierNamesPublished: [code], currency: 'KRW',
  koreaChecks: letters.map(k => signals.includes(k) ? 's' : 'u').join('')
});
const row = record(['B5', 'C11', 'K5', 'G5']);
const flagged = { ...row, supplierIndividual: [true] };
const unknown = { ...row, supplier: 'individual #abcdef012345' };
const rows = [row, flagged, unknown];
const original = JSON.stringify(rows);
run('searchText', row);
for (const c of rows) run('resolveLocalSupplier', c, { [code]: {
  names: ['=PRIVATE_TEST', 'OTHER_ALIAS'], ids: ['SECRET_ID'], addresses: ['SECRET_ADDRESS']
} });
assert.equal(JSON.stringify(rows), original);
assert.equal(run('displaySupplier', row), '=PRIVATE_TEST');
assert.match(run('searchText', row), /private/i);
assert.equal(run('hasLocalName', unknown), false);
const meta = { dataset: 'test', page: 1, totalPages: 1, totalResults: rows.length };
const csv = run('rowsToCsv', rows, true);
const json = run('rowsToJson', rows, meta, true);
assert.ok(csv.includes("'=PRIVATE_TEST"));
assert.equal(JSON.parse(json).privateSupplierNames, true);
assert.deepEqual(JSON.parse(json).records.map(r => r.supplier), ['=PRIVATE_TEST', '=PRIVATE_TEST', unknown.supplier]);
assert.doesNotMatch(csv + json, /SECRET_|OTHER_ALIAS/);
for (const text of [run('rowsToCsv', rows), run('rowsToJson', rows, meta), run('pageSummaryForCopy', rows, meta)]) {
  assert.doesNotMatch(text, /PRIVATE_TEST|SECRET_|OTHER_ALIAS/);
  assert.ok(text.includes(code));
}
const result = run('exportRecord', row);
assert.equal(result.index, 0);
assert.equal(result.indexStatus, 'partly checked');
assert.ok(result.uncheckedFamilies);
assert.match(result.scoreContributions, /kr-bid-gap .*5\.2 \[counted\]/);
assert.equal((result.scoreContributions.match(/-4\.4 \[counted\]/g) || []).length, 1);
assert.ok(result.scoreContributions.includes('-4.4 [same family]'));
assert.equal(run('scoreLevel', 0, true, 1, 1).id, 'offset');
const clear = record([]);
clear.koreaChecks = letters.map(k => k === 'B12' ? 'c' : 'u').join('');
assert.match(run('exportRecord', clear).scoreContributions, /clear\): -5\.8 \[counted\]/);
console.log('Private downloads, public copy, offsets, ties and negative clear checks passed.');
