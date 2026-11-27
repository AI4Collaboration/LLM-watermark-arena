import glob,re,hashlib,zlib,numpy as np
docs={}
for f in sorted(glob.glob('samples/*.txt')):
    docs[f]=re.findall(r"[a-z']+",open(f,encoding='utf-8').read().lower())
names=list(docs)
def report(label, green):
    props={}
    for f,w in docs.items():
        props[f]=np.mean([1.0 if green(x) else 0.0 for x in w])
    allw=[x for w in docs.values() for x in w]
    p0=np.mean([1.0 if green(x) else 0.0 for x in allw])
    out=[]
    for f,w in docs.items():
        n=len(w); z=(props[f]-p0)/np.sqrt(p0*(1-p0)/n)
        out.append((f.split('/')[-1],round(z,2)))
    return p0,out
cands={}
for name,fn in [('md5',lambda w:int(hashlib.md5(w.encode()).hexdigest(),16)),
                ('sha1',lambda w:int(hashlib.sha1(w.encode()).hexdigest(),16)),
                ('sha256',lambda w:int(hashlib.sha256(w.encode()).hexdigest(),16)),
                ('crc32',lambda w:zlib.crc32(w.encode())),
                ('adler',lambda w:zlib.adler32(w.encode())),
                ('sumch',lambda w:sum(map(ord,w))),
                ('len',lambda w:len(w))]:
    for mod in [2,3,4]:
        for r in range(mod):
            cands[f'{name}%{mod}=={r}']=(lambda fn,mod,r: (lambda w: fn(w)%mod==r))(fn,mod,r)
for k,g in cands.items():
    p0,out=report(k,g)
    hi=[x for x in out if abs(x[1])>2.5]
    if len(hi)>=2: print(k, round(p0,3), out)
