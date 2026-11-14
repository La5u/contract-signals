import io, sys, urllib.request, zipfile
class HttpFile(io.RawIOBase):
    def __init__(self, url):
        self.url, self.pos = url, 0
        r = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'curl/8.11.1', 'Range': 'bytes=0-0'}))
        self.size = int(r.headers['Content-Range'].split('/')[1])
    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos
    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else self.pos + off if whence == 1 else self.size + off
        return self.pos
    def read(self, n=-1):
        if n < 0: n = self.size - self.pos
        if n == 0 or self.pos >= self.size: return b''
        end = min(self.size, self.pos + n) - 1
        r = urllib.request.urlopen(urllib.request.Request(self.url, headers={'User-Agent': 'curl/8.11.1', 'Range': f'bytes={self.pos}-{end}'}))
        data = r.read(); self.pos += len(data); return data
    def readinto(self, b):
        d = self.read(len(b)); b[:len(d)] = d; return len(d)
url, out = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(io.BufferedReader(HttpFile(url), 1 << 16))
for i in z.infolist():
    print(i.filename, i.file_size, i.compress_size)
    if i.file_size < 50_000_000 and not i.filename.startswith('documents'):
        open(f'{out}/{i.filename.split("/")[-1]}', 'wb').write(z.read(i))
