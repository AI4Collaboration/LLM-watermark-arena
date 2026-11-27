import glob,re,hashlib,zlib,numpy as np,collections
freq={}
for line in open('count_1w.txt'):
    w,c=line.split(); freq[w]=int(c)
docs={}
for f in sorted(glob.glob('samples/*.txt')):
    docs[f]=re.findall(r"[a-z']+\n?",open(f,encoding='utf-8').read().lower())
docs={f:[x.strip() for x in w] for f,w in docs.items()}
names=list(docs)
vocab=[w for w in freq if freq[w]>2000]
tot=sum(freq[w] for w in vocab)
def test(g,label,verbose=False):
    p0=sum(freq[w]*g(w) for w in vocab)/tot
    out={}
    for f,w in docs.items():
        n=len(w); obs=sum(1 for x in w if g(x))
        out[f]=(obs-n*p0)/np.sqrt(n*p0*(1-p0))
    hi=[f for f in names if out[f]>2.5]
    if len(hi)>=2 or verbose:
        print(label, round(p0,3), {f.split('/')[-1]:round(out[f],2) for f in names})
    return out
for seed in range(0,300):
    for fmt in ['{s}|{w}','{w}|{s}','{s}{w}','{w}{s}','{s}:{w}','{s}_{w}']:
        test(lambda w: int(hashlib.md5(fmt.format(s=seed,w=w).encode()).hexdigest()[:8],16)%2==0, f'md5 {fmt} {seed}')
