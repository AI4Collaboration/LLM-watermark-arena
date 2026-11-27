import glob,re,hashlib,itertools
docs={}
for f in sorted(glob.glob('samples/*.txt')):
    s=open(f,encoding='utf-8').read().lower()
    docs[f]=re.findall(r"[a-z']+",s)
names=list(docs)
def h(s):
    return int(hashlib.md5(s.encode()).hexdigest()[:8],16)
def zs(seed, mode):
    out={}
    for f,w in docs.items():
        if mode=='word':
            g=sum(1 for x in w if h(f"{seed}|{x}")%2==0); n=len(w)
        else:
            g=sum(1 for i in range(1,len(w)) if h(f"{seed}|{w[i-1]}")%2==0); n=len(w)-1
        out[f]=(g-n/2)/(0.5*n**0.5)
    return out
for mode in ['word','prev']:
    hits=[]
    for seed in range(2000):
        z=zs(seed,mode)
        hi=[f for f in names if z[f]>2.5]
        lo=[f for f in names if abs(z[f])<1.2]
        if len(hi)>=2 and len(hi)+len(lo)==6:
            hits.append((seed,{f:round(z[f],1) for f in names}))
    print(mode, len(hits))
    for x in hits[:10]: print('  ',x)
