// Which functions declared directly in startExplorer use none of its local state?
const ts = require('/home/lasu/coding/clearframe/node_modules/typescript');
const fs = require('fs');
const text = fs.readFileSync(process.argv[2], 'utf8');
const sf = ts.createSourceFile('script.js', text, ts.ScriptTarget.Latest, true, ts.ScriptKind.JS);
const start = sf.statements.find(s => ts.isFunctionDeclaration(s) && s.name.text === 'startExplorer');
const local = new Set(), fns = new Map();
for (const st of start.body.statements) {
  if (ts.isFunctionDeclaration(st)) { local.add(st.name.text); fns.set(st.name.text, st); }
  else if (ts.isVariableStatement(st)) for (const d of st.declarationList.declarations) {
    const walk = n => { if (ts.isIdentifier(n)) local.add(n.text); else ts.forEachChild(n, walk); };
    walk(d.name);
  }
}
const uses = new Map();
for (const [name, fn] of fns) {
  const used = new Set();
  const visit = n => {
    if (ts.isIdentifier(n)) {
      const p = n.parent;
      const isProp = (ts.isPropertyAccessExpression(p) && p.name === n) || (ts.isPropertyAssignment(p) && p.name === n) || (ts.isMethodDeclaration(p) && p.name === n);
      if (!isProp && local.has(n.text) && n.text !== name) used.add(n.text);
      if (ts.isShorthandPropertyAssignment(p) && local.has(n.text)) used.add(n.text);
    }
    ts.forEachChild(n, visit);
  };
  ts.forEachChild(fn, visit);
  uses.set(name, used);
}
// Fixpoint: liftable if every local it uses is itself a liftable function.
const liftable = new Set(fns.keys());
let changed = true;
while (changed) { changed = false; for (const n of [...liftable]) if ([...uses.get(n)].some(u => !liftable.has(u))) { liftable.delete(n); changed = true; } }
const lines = n => { const a = sf.getLineAndCharacterOfPosition(fns.get(n).getStart()).line + 1, b = sf.getLineAndCharacterOfPosition(fns.get(n).end).line + 1; return [a, b]; };
const out = [...liftable].map(n => [n, ...lines(n), [...uses.get(n)].join(',')]).sort((a, b) => a[1] - b[1]);
console.log(`${fns.size} inner functions, ${liftable.size} liftable, ${out.reduce((s, r) => s + r[2] - r[1] + 1, 0)} lines`);
for (const r of out) console.log(r.join('\t'));
if (process.argv[3] === '--blockers') {
  const count = new Map();
  for (const [n, u] of uses) if (!liftable.has(n)) for (const x of u) count.set(x, (count.get(x) || 0) + 1);
  console.log([...count].sort((a, b) => b[1] - a[1]).slice(0, 30).map(([k, v]) => `${k}:${v}`).join(' '));
  for (const [n, u] of uses) if (!liftable.has(n) && u.size <= 2) console.log('near', n, lines(n).join('-'), [...u].join(','));
}
