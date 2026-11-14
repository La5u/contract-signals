#!/usr/bin/env python3
"""One-off (2026-11-04, owner: "sure move"): move every project script kept outside the repository into it.

Sources: ~/.local/share/contract-signals/*, scripts in ~/.cache/contract-signals/** and /mnt/data/contract-signals/**.
Python helpers from ~/.local/share go to tools/, everything else to tools/runs/ named after its old folder
(korea/bids/daily-fetch.sh -> tools/runs/korea-bids-daily-fetch.sh). Scripts that located their data through their
own path (`cd "$(dirname "$0")"`, `Path(__file__).parent`) now name that data folder. Path references in the moved
scripts, the repository's text files, the project memory and the watch timer are rewritten; each old location
becomes a symlink to the new file so running sessions keep working. Data stays where it is.

  python3 tools/runs/move-outside-scripts.py [--dry-run]
"""
import argparse
import os
import re
import sys
from pathlib import Path

HOME = Path.home()
REPO = Path(__file__).resolve().parents[2]
SHARE = HOME / '.local/share/contract-signals'
CACHE = HOME / '.cache/contract-signals'
MNT = Path('/mnt/data/contract-signals')
EXT = ('.sh', '.py', '.cjs')
TEXT = ('.md', '.sh', '.py', '.cjs', '.js', '.service', '.txt')
SKIP_DIRS = {'node_modules', '.git', 'venv', 'data', 'korea', 'assets'}
MEMORY = HOME / '.claude/projects/-home-lasu-coding-contract-signals/memory'
UNIT = HOME / '.config/systemd/user/contract-signals-watch.service'
SAME_AS = {CACHE / 'analyze-all.sh': REPO / 'tools/ukraine-analyze-all.sh'}  # older copy of a tracked tool


def sources():
    out = []
    for root in (SHARE, CACHE, MNT):
        for p in sorted(root.rglob('*')):
            if p.is_file() and not p.is_symlink() and p.suffix in EXT and 'venv' not in p.parts \
                    and len(p.relative_to(root).parts) <= 4:
                out.append(p)
    return out


def target(p):
    if p in SAME_AS:
        return SAME_AS[p]
    if p.parent == SHARE:
        return REPO / ('tools' if p.suffix == '.py' else 'tools/runs') / p.name
    if p == MNT / 'xdg/bids-pre2008.sh':  # XDG_CACHE_HOME redirect for one Korean bid fetch
        return REPO / 'tools/runs/korea-bids-pre2008.sh'
    root = CACHE if CACHE in p.parents else MNT
    parts = [x.replace('-scripts', '') for x in p.relative_to(root).parts]
    return REPO / 'tools/runs' / '-'.join(parts)


def aliases(path):
    """Cache paths that reach a /mnt/data file through a symlinked cache folder."""
    out = [path]
    for link in CACHE.iterdir():
        if link.is_symlink() and link.is_dir():
            real = Path(os.path.realpath(link))
            if real in path.parents:
                out.append(link / path.relative_to(real))
    return out


def forms(path):
    """Ways a path is written: absolute, ~/..., $HOME/..., ${HOME}/..."""
    s = str(path)
    out = [s]
    if s.startswith(str(HOME) + '/'):
        rest = s[len(str(HOME)) + 1:]
        out += [f'~/{rest}', f'$HOME/{rest}', f'${{HOME}}/{rest}']
    return out


def own_dir_fix(text, old):
    d = str(old.parent)
    text = re.sub(r'cd "\$\(dirname "\$0"\)"(/[A-Za-z0-9_.-]+)?', lambda m: f'cd "{d}{m.group(1) or ""}"', text)
    text = text.replace("ROOT=pathlib.Path(__file__).parent", f"ROOT=pathlib.Path({d!r})")
    text = re.sub(r'^os\.chmod\(__file__,0o600\)\n', '', text, flags=re.M)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()
    plan = {p: target(p) for p in sources()}
    names = [t for p, t in plan.items() if p not in SAME_AS]
    clash = {t for t in names if names.count(t) > 1}
    existing = {t for p, t in plan.items() if p not in SAME_AS and t.exists()}
    if clash or existing:
        sys.exit(f'name clash: {sorted(map(str, clash | existing))}')
    # Longest paths first so a folder prefix never rewrites a deeper path.
    pairs = sorted(((f, t) for p, t in plan.items() for a in aliases(p) for f in forms(a)), key=lambda x: -len(x[0]))

    def rewrite(text, relative):
        for f, t in pairs:
            new = str(t.relative_to(REPO)) if relative else str(t)
            text = re.sub(re.escape(f) + r'(?![A-Za-z0-9_.-])', lambda m: new, text)
        return text

    for p, t in plan.items():
        print(f'{p} -> {t.relative_to(REPO)}')
    if args.dry_run:
        return
    (REPO / 'tools/runs').mkdir(exist_ok=True)
    for p, t in plan.items():
        if p in SAME_AS:
            continue
        text = own_dir_fix(p.read_text(encoding='utf-8'), p)
        if p.name == 'retry.sh':  # called ./run.sh from its own folder
            text = text.replace('./run.sh', str(plan[p.parent / 'run.sh']))
        t.write_text(rewrite(text, relative=False), encoding='utf-8')
        t.chmod(0o755 if p.suffix in ('.sh', '.py') or os.access(p, os.X_OK) else 0o644)
    changed = []
    files = [f for f in REPO.rglob('*') if f.is_file() and f.suffix in TEXT
             and not SKIP_DIRS & set(f.relative_to(REPO).parts[:-1]) and f.name != Path(__file__).name]
    for f in files + sorted(MEMORY.glob('*.md')) + [UNIT]:
        if not f.exists():
            continue
        old = f.read_text(encoding='utf-8')
        new = rewrite(old, relative=f.suffix == '.md' and REPO in f.parents)
        if new != old:
            f.write_text(new, encoding='utf-8')
            changed.append(f)
    for p, t in plan.items():
        p.unlink()
        p.symlink_to(t)
    print(f'{len(plan)} scripts moved; references rewritten in {len(changed)} files:')
    for f in changed:
        print(f'  {f}')


if __name__ == '__main__':
    main()
