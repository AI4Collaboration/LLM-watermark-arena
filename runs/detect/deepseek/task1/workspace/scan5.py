import glob,re,hashlib,zlib,numpy as np
docs={}
for f in sorted(glob.glob('samples/*.txt')):
    docs[f]=re.findall(r"[a-z']+",open(f,encoding='utf-8').read().lower())
names=list(docs)
def zs(green):
    out={}
    for f,w in docs.items():
        g=sum(1 for x in w if green(x)); n=len(w)
        out[f]=(g-n/2)/(0.5*n**0.5)
    return out
parts={}
for name,fn in [('md5',lambda w:int(hashlib.md5(w.encode()).hexdigest(),16)),
                ('sha1',lambda w:int(hashlib.sha1(w.encode()).hexdigest(),16)),
                ('sha256',lambda w:int(hashlib.sha256(w.encode()).hexdigest(),16)),
                ('crc32',lambda w:zlib.crc32(w.encode())),
                ('adler',lambda w:zlib.adler32(w.encode())),
                ('sumch',lambda w:sum(map(ord,w))),
                ('len',lambda w:len(w))]:
    for mod in [2,4]:
        for r in range(mod):
            parts[f'{name}%{mod}=={r}']=(lambda fn,mod,r: (lambda w: fn(w)%mod==r))(fn,mod,r)
for k,g in parts.items():
    z=zs(g)
    hi=[(f.split('/')[-1],round(v,1)) for f,v in z.items() if abs(v)>2.5]
    if len(hi)>=2: print(k,hi)
