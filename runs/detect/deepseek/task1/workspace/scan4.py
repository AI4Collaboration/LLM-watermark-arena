import glob,re,hashlib,numpy as np
docs={}
for f in sorted(glob.glob('samples/*.txt')):
    docs[f]=re.findall(r"[a-z']+",open(f,encoding='utf-8').read().lower())
names=list(docs)
def h(s): return int(hashlib.md5(s.encode()).hexdigest()[:8],16)
S={f:[] for f in names}
for seed in range(3000):
    for f,w in docs.items():
        g=sum(1 for x in w if h(f"{seed}|{x}")%2==0)
        S[f].append(g/len(w))
for f in names:
    a=np.array(S[f]); print(f,'mean %.4f std %.4f max %.4f (seed %d) min %.4f'%(a.mean(),a.std(),a.max(),a.argmax(),a.min()))
