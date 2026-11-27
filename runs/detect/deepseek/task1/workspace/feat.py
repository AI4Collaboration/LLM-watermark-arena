import glob,re,collections,numpy as np,string
docs={}
for f in sorted(glob.glob('samples/*.txt')):
    docs[f]=re.findall(r"[a-z']+",open(f,encoding='utf-8').read().lower())
names=list(docs)
allw=[x for w in docs.values() for x in w]
def feat(w):
    return {
     'len%2':len(w)%2,
     'len%3':len(w)%3,
     'first':w[0],
     'last':w[-1],
     'firstvowel':w[0] in 'aeiou',
     'lastvowel':w[-1] in 'aeiou',
     'nletters%2':sum(c in string.ascii_lowercase for c in w)%2,
     'has_apos':"'" in w,
     'sum%2':sum(map(ord,w))%2,
     'sum%3':sum(map(ord,w))%3,
    }
keys=list(feat('a').keys())
for k in keys:
    vals=[feat(w)[k] for w in allw]
    if k in ('first','last'):
        cats=sorted(set(vals))
    else:
        cats=sorted(set(vals))
    print('==',k)
    for c in cats:
        p0=np.mean([v==c for v in vals])
        if p0<0.02: continue
        line=[]
        for f,w in docs.items():
            n=len(w); obs=np.mean([feat(x)[k]==c for x in w])
            z=(obs-p0)/np.sqrt(p0*(1-p0)/n)
            line.append('%s:%+.1f'%(f[8:10],z))
        print('  %-4s p0=%.2f '%(c,p0)+' '.join(line))
