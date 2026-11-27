import glob,re,hashlib
docs={}
for f in sorted(glob.glob('samples/*.txt')):
    s=open(f,encoding='utf-8').read().lower()
    docs[f]=re.findall(r"[a-z']+",s)

def h(s):
    return int(hashlib.md5(s.encode()).hexdigest()[:8],16)

# scheme A: green if h(seed|prev) % 2 == 0
res={}
for seed in range(0,200):
    row={}
    for f,w in docs.items():
        g=sum(1 for i in range(1,len(w)) if h(f"{seed}|{w[i-1]}")%2==0)
        n=len(w)-1
        row[f]=(g/n, (g-n/2)/(0.5*n**0.5))
    res[seed]=row
# print seeds where any doc has z>3
for seed,row in res.items():
    hi=[(f,round(z,1)) for f,(p,z) in row.items() if z>3]
    if hi: print(seed,hi)
