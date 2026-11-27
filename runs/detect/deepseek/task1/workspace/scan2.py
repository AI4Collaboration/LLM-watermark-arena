import glob,re,hashlib
docs={}
for f in sorted(glob.glob('samples/*.txt')):
    s=open(f,encoding='utf-8').read().lower()
    docs[f]=re.findall(r"[a-z']+",s)
def h(s):
    return int(hashlib.md5(s.encode()).hexdigest()[:8],16)
best={f:(0,None) for f in docs}
for seed in range(3000):
    for f,w in docs.items():
        n=len(w)
        g=sum(1 for x in w if h(f"{seed}|{x}")%2==0)
        z=(g-n/2)/(0.5*n**0.5)
        if abs(z)>abs(best[f][0]): best[f]=(z,seed)
for f,(z,seed) in best.items(): print(f, round(z,2), seed)
