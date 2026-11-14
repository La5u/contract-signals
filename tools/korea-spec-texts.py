#!/usr/bin/env python3
"""Text of every Korean advance-specification document (사전규격 첨부 규격서), owner 2026-11-05: "text only, all years".

The advance-specification rows (tools/fetch-korea-prespec-plans-prices.py, spec-<kind>/<YYYYMM>.jsonl.gz) link up to
five documents each (specDocFileUrl1-5, g2b.go.kr, 2002-2026, 2.28 million links). The originals average about 2 MB
(HWP, PDF, Excel, zip), about 4-5 TB in all, so each file is downloaded, its text extracted and the original deleted;
only the text and the file's metadata are kept. Formats without an extractor here (old .doc/.xls/.ppt, HWP 3,
images) keep their original under originals/ when it is under 2 MB, so they can be extracted later.

  list   (on the Mac) every distinct link with its spec number, kind, slot and receipt month -> links.tsv.gz
  fetch  (on the home server) downloads month by month, newest first, 30 workers (g2b latency-bound, about 4 s a file; 30 gives ~7 files/s)

Output, one line per link: <out>/<kind>/<YYYYMM>.jsonl.gz with bfSpecRgstNo, slot, url, status, bytes, sha256,
content type and disposition as sent, format, text (cut at 2 MB of characters), note. A month is written to
<YYYYMM>.part line by line and gzipped when complete, so a stopped run resumes where it was. Waits while less than
10 GB is free (owner 2026-11-04) and backs off ten minutes on HTTP 429 or a run of connection errors.

  python3 -I tools/korea-spec-texts.py list --out /tmp/links.tsv.gz
  python3 -I tools/korea-spec-texts.py fetch --links links.tsv.gz --out /data/contract-signals/cache/korea/spec-texts
"""
import argparse
import gzip
import hashlib
import io
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
import zipfile
import zlib
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from pathlib import Path

PRESPEC = Path.home() / '.cache/contract-signals/korea/prespec'
KINDS = ('Thng', 'Servc', 'Cnstwk', 'Frgcpt')
FREE_MIN = 10 * 1024 ** 3
MAX_TEXT = 2_000_000
MAX_BYTES = 300 * 1024 ** 2
BIG = 20 * 1024 ** 2          # files (or zip contents) above this take one of BIG_SLOTS, so 30 workers can't stack 300 MB files
BIG_SLOTS = threading.BoundedSemaphore(2)
KEEP_ORIGINAL = 2 * 1024 ** 2   # 20 MB would have kept ~100 GB (2 % of files, 2.4 MB each)
AGENT = 'contract-signals research (lasu.dev)'
TMP = Path(tempfile.gettempdir())


# ---------------------------------------------------------------- list

def make_list(out):
    seen, n = set(), 0
    with gzip.open(out, 'wt', encoding='utf-8') as fo:
        for kind in KINDS:
            for path in sorted((PRESPEC / f'spec-{kind}').glob('*.jsonl.gz')):
                with gzip.open(path, 'rt', encoding='utf-8') as f:
                    for line in f:
                        row = json.loads(line)
                        for slot in range(1, 6):
                            url = (row.get(f'specDocFileUrl{slot}') or '').strip()
                            if not url or url in seen:
                                continue
                            seen.add(url)
                            month = re.sub(r'\D', '', row.get('rcptDt') or row.get('rgstDt') or '')[:6] or path.name[:6]
                            fo.write(f'{kind}\t{month}\t{row.get("bfSpecRgstNo", "")}\t{slot}\t{url}\n')
                            n += 1
    print(f'{n} distinct links -> {out}')


# ---------------------------------------------------------------- extractors

def hwp5_text(data):
    """Text of an HWP 5 document: the PARA_TEXT records of every BodyText section (zlib-deflated when flagged)."""
    import olefile
    ole = olefile.OleFileIO(io.BytesIO(data))
    header = ole.openstream('FileHeader').read()
    compressed, distributed = bool(header[36] & 1), bool(header[36] & 4)
    if distributed:
        return None, 'hwp distribution document (encrypted body)'
    sections = sorted((e for e in ole.listdir() if len(e) == 2 and e[0] == 'BodyText'),
                      key=lambda e: int(re.sub(r'\D', '', e[1]) or 0))
    parts = []
    for entry in sections:
        raw = ole.openstream(entry).read()
        if compressed:
            raw = zlib.decompress(raw, -15)
        pos = 0
        while pos + 4 <= len(raw):
            head = struct.unpack_from('<I', raw, pos)[0]
            pos += 4
            tag, size = head & 0x3ff, head >> 20
            if size == 0xfff:
                size = struct.unpack_from('<I', raw, pos)[0]
                pos += 4
            if tag == 67:   # HWPTAG_PARA_TEXT
                parts.append(para_text(raw[pos:pos + size]))
            pos += size
    return '\n'.join(parts), ''


def para_text(buf):
    out, i, n = [], 0, len(buf) // 2
    chars = struct.unpack(f'<{n}H', buf[:n * 2])
    while i < n:
        c = chars[i]
        if c >= 32:
            out.append(chr(c))
            i += 1
        elif c in (10, 13):
            out.append('\n')
            i += 1
        elif c == 9:
            out.append('\t')
            i += 8
        elif c in (0, 24, 25, 26, 27, 28, 29, 30, 31):
            i += 1
        else:   # extended and inline controls take 8 characters
            i += 8
    return ''.join(out)


XML_PARTS = re.compile(r'^(Contents/section\d+\.xml|word/(document|header\d*|footer\d*)\.xml|xl/sharedStrings\.xml|'
                       r'xl/worksheets/sheet\d+\.xml|ppt/slides/slide\d+\.xml|content\.xml)$')


def xml_text(xml):
    xml = re.sub(rb'</(hp:p|w:p|a:p|row|si|text:p|P)>', b'\n', xml)
    return re.sub(r'[ \t]+', ' ', re.sub(r'<[^>]+>', ' ', xml.decode('utf-8', 'replace')))


def zip_text(data, depth):
    zf = zipfile.ZipFile(io.BytesIO(data))
    names = zf.namelist()
    office = [n for n in names if XML_PARTS.match(n)]
    if office and sum(zf.getinfo(n).file_size for n in office) > MAX_BYTES:   # a zip bomb would fill memory
        return None, 'office/hwpx xml over MAX_BYTES unpacked, skipped'
    if office:
        return '\n'.join(xml_text(zf.read(n)) for n in sorted(office, key=natural)), 'office/hwpx xml'
    parts, notes, unpacked = [], [], 0
    for info in zf.infolist():   # an archive of documents
        if info.is_dir() or info.file_size > MAX_BYTES:
            continue
        unpacked += info.file_size
        if unpacked > MAX_BYTES:
            notes.append('rest skipped: over MAX_BYTES unpacked')
            break
        name = member_name(info)
        text, fmt, note = extract(zf.read(info), depth + 1)
        notes.append(f'{name}: {fmt}' + (f' ({note})' if note else ''))
        if text:
            parts.append(f'=== {name}\n{text}')
    return '\n'.join(parts), 'zip: ' + '; '.join(notes)[:2000]


def member_name(info):
    if info.flag_bits & 0x800:
        return info.filename
    try:
        return info.filename.encode('cp437').decode('cp949')
    except (UnicodeEncodeError, UnicodeDecodeError):
        return info.filename


def natural(name):
    return [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', name)]


PDF_META = ('Title', 'Subject', 'Keywords', 'Author', 'Creator', 'Producer', 'CreationDate', 'ModDate')


def pdf_info(data):
    meta = {}
    with tempfile.NamedTemporaryFile(suffix='.pdf', dir=TMP) as tmp:
        tmp.write(data)
        tmp.flush()
        info = subprocess.run(['pdfinfo', '-enc', 'UTF-8', tmp.name], capture_output=True, timeout=60)
    for line in info.stdout.decode('utf-8', 'replace').splitlines():
        key, _, value = line.partition(':')
        if key in PDF_META and value.strip():
            meta[key] = value.strip()[:300]
    return meta


def pdf_text(data):
    with tempfile.NamedTemporaryFile(suffix='.pdf', dir=TMP) as tmp:
        tmp.write(data)
        tmp.flush()
        run = subprocess.run(['pdftotext', '-layout', '-enc', 'UTF-8', tmp.name, '-'], capture_output=True, timeout=300)
    return run.stdout.decode('utf-8', 'replace'), '' if run.returncode == 0 else f'pdftotext exit {run.returncode}'


HWP_PROPS = {2: 'title', 3: 'subject', 4: 'author', 5: 'keywords', 6: 'comments', 8: 'lastSavedBy', 9: 'application',
             12: 'created', 13: 'saved'}
OFFICE_META = re.compile(rb'<(dc:title|dc:creator|cp:lastModifiedBy|dcterms:created|dcterms:modified|Company|Application|'
                         rb'Manager)\b[^>]*>([^<]{1,300})<')
HPF_META = re.compile(rb'<opf:(title)>([^<]{1,300})<|<opf:meta name="(creator|lastsaveby|CreatedDate|ModifiedDate)"[^>]*>'
                      rb'([^<]{1,300})<')


def doc_meta(data, depth=0):
    """Who wrote and last saved a file, and when (document properties). Originals are deleted, so this is the only
    copy: a spec written on a bidder's computer names that firm here (owner wants every field, 2026-11-04)."""
    meta = {}
    try:
        if data[:5] == b'%PDF-':
            meta = pdf_info(data)
        elif data[:8] == b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1':
            import olefile
            from datetime import datetime, timedelta
            ole = olefile.OleFileIO(io.BytesIO(data))
            if ole.exists('\x05HwpSummaryInformation'):   # olefile misreads HWP strings: cut at the first NUL
                for pid, value in ole.getproperties('\x05HwpSummaryInformation', convert_time=False).items():
                    name = HWP_PROPS.get(pid)
                    if name in ('created', 'saved') and isinstance(value, int) and value > 0:
                        value = (datetime(1601, 1, 1) + timedelta(seconds=value if value < 10 ** 12 else value / 10 ** 7)).isoformat()
                    elif name and isinstance(value, (str, bytes)):
                        value = (value.decode('utf-8', 'replace') if isinstance(value, bytes) else value).split('\x00')[0].strip()
                    if name and value:
                        meta[name] = str(value)[:300]
            else:
                m = ole.get_metadata()
                for name in ('title', 'author', 'last_saved_by', 'company', 'manager', 'creating_application',
                             'create_time', 'last_saved_time'):
                    value = getattr(m, name, None)
                    if isinstance(value, bytes):
                        value = value.decode('cp949', 'replace')
                    if value:
                        meta[name] = str(value).strip('\x00 ')[:300]
        elif data[:4] == b'PK\x03\x04':
            zf = zipfile.ZipFile(io.BytesIO(data))
            names = set(zf.namelist())
            if 'Contents/content.hpf' in names:
                for m in HPF_META.finditer(zf.read('Contents/content.hpf')[:200_000]):
                    key, value = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
                    meta[key.decode()] = value.decode('utf-8', 'replace').strip()
            elif 'docProps/core.xml' in names:
                for part in ('docProps/core.xml', 'docProps/app.xml'):
                    if part in names:
                        for m in OFFICE_META.finditer(zf.read(part)[:200_000]):
                            meta[m.group(1).decode().split(':')[-1]] = m.group(2).decode('utf-8', 'replace').strip()
            elif depth == 0:   # an archive of documents: each member's properties, the first 30
                for info in [i for i in zf.infolist() if not i.is_dir() and i.file_size <= BIG][:30]:
                    inner = doc_meta(zf.read(info), depth + 1)
                    if inner:
                        meta.setdefault('members', {})[member_name(info)] = inner
    except Exception as error:   # damaged properties: note it, keep the text
        meta['error'] = f'{type(error).__name__}: {str(error)[:100]}'
    return {k: v for k, v in meta.items() if v}


def sniff(data):
    if data[:5] == b'%PDF-':
        return 'pdf'
    if data[:4] == b'PK\x03\x04':
        return 'zip'
    if data[:8] == b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1':
        return 'ole'
    if data[:17] == b'HWP Document File':
        return 'hwp3'
    if b'<HWPML' in data[:400]:
        return 'hwpml'
    if data[:3] == b'\xef\xbb\xbf' or data[:5].lower() in (b'<html', b'<!doc'):
        return 'text/html'
    if data[:4] in (b'\x89PNG', b'GIF8') or data[:3] == b'\xff\xd8\xff':
        return 'image'
    return 'unknown'


def extract(data, depth=0):
    """(text, format, note) of one file."""
    fmt = sniff(data)
    try:
        if fmt == 'pdf':
            text, note = pdf_text(data)
        elif fmt == 'zip' and depth < 2:
            text, note = zip_text(data, depth)
        elif fmt == 'ole':
            import olefile
            ole = olefile.OleFileIO(io.BytesIO(data))
            if ole.exists('FileHeader') and ole.exists('BodyText'):
                fmt = 'hwp5'
                text, note = hwp5_text(data)
            elif ole.exists('Workbook') or ole.exists('Book'):
                import xlrd
                fmt = 'xls'
                book = xlrd.open_workbook(file_contents=data, on_demand=True, logfile=io.StringIO())
                text = '\n'.join('\t'.join(str(v) for v in sheet.row_values(r) if v != '')
                                 for sheet in book.sheets() for r in range(sheet.nrows))
                note = ''
            else:
                fmt = 'ole:' + ','.join(sorted('/'.join(e) for e in ole.listdir())[:3])
                text, note = None, 'no extractor'
        elif fmt == 'hwpml':   # Hancom's XML format (.hml); embedded images are base64 in BINDATASTORAGE
            text, note = xml_text(re.sub(rb'<BINDATASTORAGE.*?</BINDATASTORAGE>', b'', data, flags=re.S)), ''
        elif fmt == 'text/html':
            text, note = data.decode('utf-8', 'replace'), ''
        elif fmt == 'unknown' and len(data) < 5_000_000 and b'\x00' not in data[:4096]:
            for encoding in ('utf-8', 'cp949'):   # plain .txt files
                try:
                    text, fmt, note = data.decode(encoding), f'text/{encoding}', ''
                    break
                except UnicodeDecodeError:
                    text, note = None, 'no extractor'
        else:
            text, note = None, 'no extractor'
    except Exception as error:   # a damaged file: record it, keep going
        text, note = None, f'{type(error).__name__}: {str(error)[:200]}'
    return text, fmt, note


# ---------------------------------------------------------------- fetch

class Backoff:
    def __init__(self):
        self.lock, self.until, self.errors = threading.Lock(), 0.0, 0

    def wait(self):
        while True:
            with self.lock:
                left = self.until - time.time()
            if left <= 0:
                return
            time.sleep(min(left, 60))

    def hit(self, reason):
        with self.lock:
            self.errors += 1
            if reason == 429 or self.errors >= 20:
                self.until, self.errors = time.time() + 600, 0
                print(f'backing off 10 min ({reason}) {time.strftime("%F %T")}', flush=True)

    def ok(self):
        with self.lock:
            self.errors = 0


def download(url, backoff):
    for attempt in range(5):
        backoff.wait()
        try:
            request = urllib.request.Request(url, headers={'User-Agent': AGENT})
            with urllib.request.urlopen(request, timeout=180) as response:
                data = response.read(BIG + 1)
                held = len(data) > BIG
                if held:
                    BIG_SLOTS.acquire()
                try:
                    if held:
                        data += response.read(MAX_BYTES + 1 - len(data))
                    # read(n) returns a short result, without an error, when the connection drops mid-file
                    # (seen 2026-11-06: 12,213,121 of 12,264,642 bytes, a broken zip); retry those
                    expected = response.headers.get('Content-Length', '')
                    if expected.isdigit() and len(data) < min(int(expected), MAX_BYTES + 1):
                        raise ConnectionError(f'short read {len(data)} of {expected}')
                except BaseException:
                    if held:
                        BIG_SLOTS.release()
                    raise
                backoff.ok()
                return 200, data, response.headers.get('Content-Type', ''), response.headers.get('Content-Disposition', ''), held
        except urllib.error.HTTPError as error:
            if error.code == 429 or error.code >= 500:
                backoff.hit(error.code)
                time.sleep(10 * 2 ** attempt)
                continue
            return error.code, b'', '', '', False
        except Exception as error:
            backoff.hit(type(error).__name__)
            time.sleep(10 * 2 ** attempt)
    return -1, b'', '', '', False


def handle(link, out, backoff):
    kind, month, spec_no, slot, url = link
    status, data, ctype, disposition, held = download(url, backoff)
    if not held and data[:4] == b'PK\x03\x04' and zip_size(data) > BIG:
        BIG_SLOTS.acquire()
        held = True
    try:
        return record(spec_no, slot, url, status, data, ctype, disposition, out)
    finally:
        if held:
            BIG_SLOTS.release()


def zip_size(data):
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            return sum(info.file_size for info in zf.infolist())
    except Exception:
        return 0


def record(spec_no, slot, url, status, data, ctype, disposition, out):
    rec = {'bfSpecRgstNo': spec_no, 'slot': int(slot), 'url': url, 'status': status, 'bytes': len(data),
           'contentType': ctype, 'disposition': disposition}
    if data:
        rec['sha256'] = hashlib.sha256(data).hexdigest()
        if len(data) > MAX_BYTES:
            rec.update(format='too large', text=None, note=f'over {MAX_BYTES} bytes, cut')
            return rec
        text, fmt, note = extract(data)
        meta = doc_meta(data)
        if meta:
            rec['meta'] = meta
        if text is not None:
            text = text.encode('utf-16', 'surrogatepass').decode('utf-16', 'replace')   # HWP may hold lone surrogates
            text = re.sub(r'\n\s*\n+', '\n\n', text.replace('\x00', '')).strip()
        rec.update(format=fmt, text=text[:MAX_TEXT] if text else text, note=note)
        if fmt == 'pdf' and text == '':
            rec['note'] = (note + '; ' if note else '') + 'no text layer (scanned)'
        if text and len(text) > MAX_TEXT:
            rec['note'] = (note + '; ' if note else '') + f'text cut at {MAX_TEXT} of {len(text)} characters'
        if text is None and len(data) <= KEEP_ORIGINAL and fmt not in ('image', 'text/html'):
            keep = out / 'originals' / rec['sha256'][:2] / rec['sha256']
            keep.parent.mkdir(parents=True, exist_ok=True)
            if not keep.exists():
                keep.write_bytes(data)
            rec['original'] = str(keep.relative_to(out))
    return rec



def finish_month(kind, month, part, target):
    last = {}   # url -> line number of its last record; the month's text (~600 MB) is streamed, never held
    with open(part, encoding='utf-8') as f:
        for i, line in enumerate(f):
            try:
                last[json.loads(line)['url']] = i
            except ValueError:
                continue
    keep, bad = set(last.values()), 0
    tmp = target.with_suffix('.tmp')
    with open(part, encoding='utf-8') as f, gzip.open(tmp, 'wt', encoding='utf-8') as fz:
        for i, line in enumerate(f):
            if i in keep:
                fz.write(line if line.endswith('\n') else line + '\n')
                bad += '"status": 200' not in line
    tmp.rename(target)
    part.unlink()
    print(f'{kind} {month}: {len(keep)} links, {bad} not downloaded ({time.strftime("%F %T")})', flush=True)


def fetch(links_file, out, workers):
    global TMP
    out.mkdir(parents=True, exist_ok=True)
    TMP = Path(os.environ.get('SPEC_TMP') or out / 'tmp')   # SPEC_TMP: a local dir when out is on a network mount
    TMP.mkdir(exist_ok=True)
    split = out / 'links'   # one small list per kind and month: the whole list held in memory took 1.1 GB
    if not (split / 'done').exists():
        split.mkdir(exist_ok=True)
        files = {}
        with gzip.open(links_file, 'rt', encoding='utf-8') as f:
            for line in f:
                kind, month = line.split('\t', 2)[:2]
                if (kind, month) not in files:
                    files[(kind, month)] = open(split / f'{kind}-{month}.tsv', 'w', encoding='utf-8')
                files[(kind, month)].write(line)
        for fh in files.values():
            fh.close()
        (split / 'done').write_text('')
    months = sorted((tuple(f.stem.split('-')) for f in split.glob('*.tsv')), key=lambda km: (km[1], km[0]), reverse=True)
    backoff = Backoff()
    # One queue across months: a month's last slow files no longer leave the other workers idle, and a finished
    # month is written out by a background thread while the downloads go on.
    finisher = ThreadPoolExecutor(1)
    finishing = []

    class Month:
        def __init__(self, kind, month):
            self.kind, self.month, self.pending, self.exhausted = kind, month, 0, False
            self.target = out / kind / f'{month}.jsonl.gz'
            self.part = self.target.with_suffix('').with_suffix('.part')

        def close(self):
            self.fo.close()
            finishing.append(finisher.submit(finish_month, self.kind, self.month, self.part, self.target))

    def stream():
        for kind, month in months:
            m = Month(kind, month)
            if m.target.exists():
                continue
            while shutil.disk_usage(out).free < FREE_MIN:
                print(f'less than 10 GB free, waiting 1 h ({time.strftime("%F %T")})', flush=True)
                time.sleep(3600)
            m.target.parent.mkdir(exist_ok=True)
            done = set()
            if m.part.exists():
                with open(m.part, 'rb+') as f:   # drop a line cut by a stop, or the next record would join it
                    f.seek(0, 2)
                    size = f.tell()
                    f.seek(max(0, size - 4_000_000))
                    tail = f.read()
                    cut = tail.rfind(b'\n')
                    f.truncate(size - len(tail) + cut + 1 if cut >= 0 else (0 if size <= 4_000_000 else size))
                with open(m.part, encoding='utf-8') as f:
                    for line in f:
                        try:
                            done.add(json.loads(line)['url'])
                        except ValueError:   # a line cut by a stop
                            pass
            with open(split / f'{kind}-{month}.tsv', encoding='utf-8') as f:
                todo = [link for link in (line.rstrip('\n').split('\t') for line in f) if link[4] not in done]
            m.fo = open(m.part, 'a', encoding='utf-8')
            for link in todo:
                yield m, link
            m.exhausted = True
            if m.pending == 0:
                m.close()

    with ThreadPoolExecutor(workers) as pool:
        queue, running = stream(), {}
        while True:   # at most 2 x workers in flight; written as they finish, so memory stays flat
            for m, link in queue:
                m.pending += 1
                running[pool.submit(handle, link, out, backoff)] = m
                if len(running) >= 2 * workers:
                    break
            if not running:
                break
            finished, _ = wait(running, return_when=FIRST_COMPLETED)
            touched = set()
            for future in finished:
                m = running.pop(future)
                m.fo.write(json.dumps(future.result(), ensure_ascii=False) + '\n')
                m.pending -= 1
                touched.add(m)
            for m in touched:
                if m.exhausted and m.pending == 0:
                    m.close()
                else:
                    m.fo.flush()
    for f in finishing:
        f.result()
    finisher.shutdown()
    print('all done', flush=True)


REPAIR = re.compile(r'BadZipFile|OleFileError|Incomplete|incomplete|pdftotext exit|no text layer|Error:')


def needs_repair(rec):
    """Records that a short read (before 2026-11-06) may have broken, and .hml files read as HTML."""
    if rec.get('refetched') or rec.get('status') != 200:
        return False
    return bool(REPAIR.search(rec.get('note') or '')) or (
        rec.get('format') == 'text/html' and '<HWPML' in (rec.get('text') or '')[:400])


def repair(out, workers):
    """Download again the records needs_repair() picks in every finished month, and rewrite that month."""
    global TMP
    TMP = Path(os.environ.get('SPEC_TMP') or out / 'tmp')   # SPEC_TMP: a local dir when out is on a network mount
    TMP.mkdir(exist_ok=True)
    backoff = Backoff()
    for target in sorted(out.glob('*/*.jsonl.gz'), key=lambda f: (f.stem, f.parent.name), reverse=True):
        old = {}   # only the picked records are held; the month (up to ~500 MB of text) is streamed twice
        with gzip.open(target, 'rt', encoding='utf-8') as f:
            for i, line in enumerate(f):
                if '"refetched"' not in line:
                    rec = json.loads(line)
                    if needs_repair(rec):
                        old[i] = rec
        if not old:
            continue
        kind, month = target.parent.name, target.name.split('.')[0]
        picks = list(old)
        with ThreadPoolExecutor(workers) as pool:
            new = dict(zip(picks, pool.map(lambda i: handle((kind, month, old[i]['bfSpecRgstNo'], old[i]['slot'],
                                                              old[i]['url']), out, backoff), picks)))
        fixed = 0
        for i, rec in new.items():
            rec['refetched'] = time.strftime('%F')
            fixed += rec.get('format') != old[i].get('format') or bool(rec.get('text')) != bool(old[i].get('text'))
        tmp = target.with_suffix('.tmp')
        with gzip.open(target, 'rt', encoding='utf-8') as f, gzip.open(tmp, 'wt', encoding='utf-8') as fz:
            for i, line in enumerate(f):
                fz.write(json.dumps(new[i], ensure_ascii=False) + '\n' if i in new else line)
        tmp.rename(target)
        print(f'repair {kind} {month}: {len(picks)} downloaded again, {fixed} changed ({time.strftime("%F %T")})', flush=True)
    print('repair done', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('list')
    p.add_argument('--out', type=Path, required=True)
    p = sub.add_parser('fetch')
    p.add_argument('--links', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--workers', type=int, default=30)
    p = sub.add_parser('repair', help='download again records broken by short reads (run beside or after fetch)')
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--workers', type=int, default=6)
    args = parser.parse_args()
    if args.command == 'list':
        make_list(args.out)
    elif args.command == 'repair':
        repair(args.out, args.workers)
    else:
        fetch(args.links, args.out, args.workers)


if __name__ == '__main__':
    main()
