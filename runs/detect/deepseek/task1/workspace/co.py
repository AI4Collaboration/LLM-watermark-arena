import glob,re,collections
docs={}
for f in sorted(glob.glob('samples/*.txt')):
    docs[f]=re.findall(r"[a-z']+",open(f,encoding='utf-8').read().lower())
names=list(docs)
cnt={f:collections.Counter(w) for f,w in docs.items()}
vocab=set().union(*[set(c) for c in cnt.values()])
rows=[]
for w in vocab:
    v=[cnt[f][w] for f in names]
    if sum(v)>=4 and sum(1 for x in v if x>0)>=2:
        rows.append((w,v))
rows.sort(key=lambda r:-sum(r[1]))
for w,v in rows[:80]: print(w,v)
