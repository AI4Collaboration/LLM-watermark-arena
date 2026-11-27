import glob,re,collections,numpy as np
docs={}
for f in sorted(glob.glob('samples/*.txt')):
    docs[f]=re.findall(r"[a-z']+",open(f,encoding='utf-8').read().lower())
names=list(docs)
cnt={f:collections.Counter(w) for f,w in docs.items()}
vocab=set().union(*[set(c) for c in cnt.values()])
N={f:len(w) for f,w in docs.items()}
tot=sum(N.values())
hits=collections.Counter()
for w in vocab:
    c={f:cnt[f][w] for f in names}
    T=sum(c.values())
    if T<5: continue
    p=T/tot
    z={f:(c[f]-N[f]*p)/np.sqrt(N[f]*p*(1-p)) for f in names}
    hi=tuple(f for f in names if z[f]>2.0)
    lo=tuple(f for f in names if z[f]<-2.0)
    if len(hi)>=2: hits[hi]+=1; print('HI',w,c,{f:round(z[f],1) for f in names})
    if len(lo)>=2: print('LO',w,c,{f:round(z[f],1) for f in names})
print(hits)
