import glob,re,hashlib,zlib,collections
docs={}
for f in sorted(glob.glob('*.txt')):
    docs[f]=re.findall(r"[A-Za-z']+",open(f,encoding='utf-8').read().lower())
fs=sorted(docs)
uniq={f:collections.Counter(ws) for f,ws in docs.items()}
allw=sorted({w for ws in docs.values() for w in ws})
print(len(allw))
res=[]
for seed in range(4000):
    sb=str(seed).encode()
    bits={w: hashlib.blake2b(w.encode(),key=sb,digest_size=1).digest()[0]&1 for w in allw}
    fr=[]
    for f in fs:
        n=sum(uniq[f].values())
        g=sum(c for w,c in uniq[f].items() if bits[w])
        fr.append(g/n)
    hi=sum(1 for x in fr if x>0.62); lo=sum(1 for x in fr if x<0.40)
    if hi>=2 and lo>=2:
        res.append((hi+lo,seed,['%.2f'%x for x in fr]))
res.sort(reverse=True)
print(len(res))
for r in res[:15]: print(r)
