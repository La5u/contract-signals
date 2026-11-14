"""Replace local copies of helpers in tools/*.py with imports from tools/common.py.
A copy is replaced only if its AST equals common's (argument names normalised), or it is in MANUAL."""
import ast, sys, re
from pathlib import Path
ROOT = Path(sys.argv[1])
COMMON = {'canonical': ['canonical'], 'sha': ['sha', 'digest', 'sha256'], 'without_hashes': ['without_hashes'],
          'require': ['require', 'check'], 'many': ['many', 'array', 'as_list'], 'text': ['text', 'scalar'],
          'load': ['load'], 'write_private': ['write_private', 'private_bytes'], 'load_gz': ['load_gz'],
          'save_json_gz': ['save_gz'], 'to_int': ['to_int']}
# Same behaviour, different spelling (checked by hand).
MANUAL = {('prepare-document-review.py', 'canonical'), ('import-boamp-sample.py', 'text'),
          ('import-boamp-sample.py', 'as_list'), ('import-prozorro.py', 'save_gz'),
          ('build-public-link-evidence.py', 'canonical'), ('audit-ukraine-discovery.py', 'canonical')}
DRY = '--dry' in sys.argv

def norm(fn):
    names = {a.arg: f'a{i}' for i, a in enumerate(fn.args.args)}
    body = [n for n in fn.body if not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str))]
    class R(ast.NodeTransformer):
        def visit_Name(self, n):
            if n.id in names: n.id = names[n.id]
            return n
        def visit_Constant(self, n):  # .encode('utf-8') == .encode()
            return n
    m = R().visit(ast.Module(body=body, type_ignores=[]))
    return ast.dump(m, annotate_fields=False) + str(len(fn.args.args))

ctree = ast.parse((ROOT / 'tools/common.py').read_text())
ref = {n.name: norm(n) for n in ctree.body if isinstance(n, ast.FunctionDef)}
alias = {local: common for common, locals_ in COMMON.items() for local in locals_}

for f in sorted((ROOT / 'tools').glob('*.py')):
    if f.name == 'common.py': continue
    src = f.read_text(encoding='utf-8'); tree = ast.parse(src); lines = src.split('\n')
    hits = []
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and n.name in alias and not n.decorator_list:
            c = alias[n.name]
            if norm(n) == ref[c] or (f.name, n.name) in MANUAL:
                hits.append((n, c))
    if not hits: continue
    # remove defs (and blank lines after them), bottom-up
    for n, _ in sorted(hits, key=lambda h: -h[0].lineno):
        start, end = n.lineno - 1, n.end_lineno
        while end < len(lines) and lines[end].strip() == '': end += 1
        del lines[start:end]
    names = sorted({(n.name, c) for n, c in hits}, key=lambda x: x[0])
    imp = 'from common import ' + ', '.join(c if c == l else f'{c} as {l}' for l, c in names) + '  # noqa: E402'
    new = '\n'.join(lines)
    tree2 = ast.parse(new); lines = new.split('\n')
    # insertion point: after the last leading import / sys.path.insert
    last = None; has_path = False
    for n in tree2.body:
        is_path = isinstance(n, ast.Expr) and 'sys.path.insert' in ast.unparse(n)
        if isinstance(n, (ast.Import, ast.ImportFrom)) or is_path:
            last = n; has_path |= is_path and 'tools' in ast.unparse(n) or is_path and '__file__' in ast.unparse(n)
        elif isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            break
    block = [imp]
    if not has_path:
        block = ['sys.path.insert(0, str(Path(__file__).resolve().parent))', imp]
        if not any(isinstance(n, ast.Import) and any(a.name == 'sys' for a in n.names) for n in tree2.body):
            block.insert(0, 'import sys')
    lines[last.end_lineno:last.end_lineno] = block
    new = '\n'.join(lines)
    # make sure sys and Path are imported
    t = ast.parse(new)
    imported = {a.asname or a.name for n in t.body if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
    first_imp = next(n for n in t.body if isinstance(n, (ast.Import, ast.ImportFrom)))
    extra = []
    if 'sys' not in imported and 'sys.path.insert' in new: extra.append('import sys')
    if 'Path' not in imported and 'Path(__file__)' in new: extra.append('from pathlib import Path')
    if extra:
        ls = new.split('\n'); ls[first_imp.lineno - 1:first_imp.lineno - 1] = extra; new = '\n'.join(ls)
    # drop now-unused plain imports (single-name lines only)
    t = ast.parse(new)
    used = {n.id for n in ast.walk(t) if isinstance(n, ast.Name)} | {ast.unparse(n).split('.')[0] for n in ast.walk(t) if isinstance(n, ast.Attribute)}
    ls = new.split('\n'); drop = []
    for n in t.body:
        if isinstance(n, ast.Import) and len(n.names) == 1 and n.lineno == n.end_lineno:
            nm = n.names[0].asname or n.names[0].name.split('.')[0]
            if nm in ('hashlib', 'gzip', 'importlib', 'os') and nm not in used and nm not in re.sub(r'^\s*import .*$', '', new, flags=re.M):
                drop.append(n.lineno - 1)
    for i in sorted(drop, reverse=True): del ls[i]
    new = '\n'.join(ls)
    ast.parse(new)
    print(f'{f.name}: {imp[:-14]}' + (f'  (+{", ".join(extra)})' if extra else '') + (f'  (-{len(drop)} unused imports)' if drop else '') + ('' if has_path else '  (+sys.path)'))
    if not DRY: f.write_text(new, encoding='utf-8')
