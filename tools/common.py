"""Small helpers shared by the tools.

Import with the tools directory on the path, as for polite_http and decp_feeds:

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from common import canonical, sha  # noqa: E402

Only helpers whose copies behaved identically live here; variants that differ in
coercion (for example text() that strips, or returns '' for None) stay in their tools.
"""
import gzip
import hashlib
import importlib.util
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def datasets(root=ROOT):
    """The explorer's dataset list (datasets.js; Node: tools/datasets.cjs), parsed as JSON."""
    text = (Path(root) / 'datasets.js').read_text(encoding='utf-8')
    prefix = 'globalThis.DATASETS = '
    start = text.find(prefix)
    if start < 0:
        raise ValueError('datasets.js: DATASETS not found')
    return json.loads(text[start + len(prefix):].strip().removesuffix(';'))


def engine_files(root=ROOT):
    """The scoring engine's files in load order: index.html's <script data-engine> (as tools/engine.cjs).
    A checkout from before the split (2026-10-20) has one engine file, script.js."""
    root = Path(root)
    if not (root / 'scoring.js').exists():
        return ['script.js']
    files = re.findall(r'<script src="([^"]+)" data-engine\b', (root / 'index.html').read_text(encoding='utf-8'))
    if not files or files[0] != 'scoring.js':
        raise ValueError('index.html: engine scripts not found')
    return files


def engine_source(root=ROOT):
    """The engine's source, files joined in load order: the same text as engine.cjs source()."""
    return '\n'.join((Path(root) / name).read_text(encoding='utf-8') for name in engine_files(root))


def canonical(value):
    """Canonical JSON bytes for hashing: sorted keys, no spaces, UTF-8, NaN refused."""
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode()


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def without_hashes(value):
    """The value with hash fields removed, so frozen evidence compares by content (hashes are metadata only)."""
    if isinstance(value, dict):
        return {k: without_hashes(v) for k, v in value.items()
                if k not in ('inputHashes', 'rawSnapshotHashes', 'checksum') and not k.lower().endswith('sha256')}
    if isinstance(value, list):
        return [without_hashes(v) for v in value]
    return value


def require(condition, message):
    if not condition:
        raise ValueError(message)


def many(value):
    """A JSON field that may hold one item, a list or nothing, as a list."""
    return value if isinstance(value, list) else [] if value is None else [value]


def text(value):
    """The '#text' of an XML-derived JSON node, or the value unchanged."""
    return value.get('#text') if isinstance(value, dict) else value


def load(name, path):
    """Load a tool script (hyphenated file names cannot be imported) from a path relative to the repository."""
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def write_private(path, blob):
    """Write a new file readable by the owner only; fails if it exists."""
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(blob)
        stream.flush()
        os.fsync(stream.fileno())


def load_gz(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def save_json_gz(path, value):
    """Reproducible gzip of indented JSON (mtime 0)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(gzip.compress((json.dumps(value, ensure_ascii=False, indent=1) + '\n').encode(), mtime=0))


def to_int(v):
    """An integer, or a string of digits with optional thousands commas; anything else is None."""
    if isinstance(v, (int, float)):
        return int(v)
    if isinstance(v, str) and re.fullmatch(r'[\d,]+', v.strip()):
        return int(v.replace(',', ''))
    return None


SERVER_MOUNT = Path.home() / 'server'     # the home server's /data, mounted by sshfs over wifi (~17 MB/s sequential)


def server_path(path):
    """The server-side path of a file or directory under the sshfs mount (symlinks resolved), else None."""
    p = Path(path).resolve()
    return f'/data/{p.relative_to(SERVER_MOUNT)}' if p.is_relative_to(SERVER_MOUNT) else None


def run_beside(path, code, args=(), stdin=b''):
    """Run the Python source `code` next to the data at `path`: on the home server over ssh when `path` lies on the
    sshfs mount, else locally. sys.argv[1] is the data path as seen there, then `args`; returns stdout (bytes).
    Through sshfs, SQLite page reads ran at ~124 KB/s and sequential reads at ~17 MB/s (2026-11-13): a scan there that
    returns little should run where the data is. `code` must use only the standard library."""
    import base64
    import shlex
    import subprocess
    remote = server_path(path)
    boot = f"import base64; exec(base64.b64decode('{base64.b64encode(code.encode()).decode()}'))"
    if remote:
        cmd = ['ssh', '-C', 'server', shlex.join(['python3', '-I', '-c', boot, remote, *map(str, args)])]
    else:
        cmd = ['python3', '-I', '-c', boot, str(Path(path).resolve()), *map(str, args)]
    return subprocess.run(cmd, input=stdin, capture_output=True, check=True).stdout


def open_beside(path, encoding='utf-8'):
    """Read a text file sequentially; one on the sshfs mount comes zstd-compressed through ssh instead (sshfs
    ~17 MB/s, 2026-11-13: a 582 MB TSV now takes 7 s). Use as a context manager, like open()."""
    import io
    import shlex
    import subprocess
    remote = server_path(path)
    if not remote:
        return open(path, encoding=encoding)

    class Stream(io.TextIOWrapper):
        def close(self):
            super().close()
            unzip.wait()
            if unzip.returncode or ssh.wait():
                raise OSError(f'reading {path} over ssh failed')

    ssh = subprocess.Popen(['ssh', 'server', shlex.join(['zstd', '-q', '-3', '-T0', '-c', '--', remote])], stdout=subprocess.PIPE)
    unzip = subprocess.Popen(['zstd', '-q', '-d', '-c'], stdin=ssh.stdout, stdout=subprocess.PIPE)
    ssh.stdout.close()
    return Stream(unzip.stdout, encoding=encoding)
