import glob,re,collections,numpy as np
freq={}
for line in open('count_1w.txt'):
    w,c=line.split(); freq[w]=int(c)
tot=sum(freq.values())
vocab=[w for w,c in sorted(freq.items(),key=lambda x:-x[1])[:3000]]
idx={w:i for i,w in enumerate(vocab)}
docs={}
for f in sorted(glob.glob('samples/*.txt')):
    docs[f]=re.findall(r"[a-z']+",open(f,encoding='utf-8').read().lower())
names=list(docs)
M=[]
for f in names:
    w=docs[f]; n=len(w); c=collections.Counter(w)
    v=np.array([c[x] for x in vocab],float)
    e=np.array([freq[x]/tot*n for x in vocab])
    M.append((v-e)/np.sqrt(e+1))
M=np.array(M)
C=np.corrcoef(M)
print('   '+' '.join('%8s'%f.split('/')[-1] for f in names))
for i,f in enumerate(names):
    print('%8s'%f.split('/')[-1]+' '+' '.join('%8.2f'%C[i,j] for j in range(len(names))))
