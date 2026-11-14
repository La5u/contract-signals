import pathlib, os, json, hashlib, datetime, time, urllib.request, urllib.error
ROOT=pathlib.Path('/home/lasu/.cache/contract-signals/document-review/boamp-review')
os.chmod(ROOT,0o700)
MAN=ROOT/'manifest.json'
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None

def save(name,data):
    p=ROOT/name
    fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'wb') as f:f.write(data)

def fetch(url,name):
    m=json.loads(MAN.read_text()) if MAN.exists() else {'requests':[], 'stopped':False}
    if m['stopped'] or len(m['requests'])>=8:raise RuntimeError('Request boundary reached')
    if m['requests']:time.sleep(2)
    entry={'url':url,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'file':name}
    body=b''
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'contract-signals bounded official-document review','Accept-Encoding':'identity'})
        try:r=urllib.request.build_opener(NoRedirect()).open(req,timeout=15)
        except urllib.error.HTTPError as e:r=e
        with r:
            entry['status']=r.code
            entry['headers']=dict(r.headers)
            body=r.read(5*1024*1024+1)
            if len(body)>5*1024*1024:
                body=body[:5*1024*1024];entry['truncated']=True;m['stopped']=True
            if r.code in (403,429) or r.code>=500:m['stopped']=True
    except Exception as e:
        entry['error']=type(e).__name__;m['stopped']=True
    entry['bytes']=len(body);entry['sha256']=hashlib.sha256(body).hexdigest()
    save(name,body)
    m['requests'].append(entry)
    fd=os.open(MAN,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
    with os.fdopen(fd,'w') as f:json.dump(m,f,indent=2)
    print({k:v for k,v in entry.items() if k!='headers'})
    return entry
if __name__=='__main__':
    import sys
    fetch(sys.argv[1],sys.argv[2])
