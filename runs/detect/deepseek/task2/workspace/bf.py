import glob,re,zlib,hashlib
docs={}
for f in sorted(glob.glob('*.txt')):
    docs[f]=re.findall(r"[A-Za-z']+",open(f,encoding='utf-8').read().lower())
fs=sorted(docs)
best=[]
for seed in range(0,3000):
    for sep in ['|','',':']:
        for alg in ['crc','md5']:
            fr=[]
            for f in fs:
                ws=docs[f]
                c=0
                for i in range(1,len(ws)):
                    s=(str(seed)+sep+ws[i-1]).encode()
                    h=zlib.crc32(s) if alg=='crc' else int(hashlib.md5(s).hexdigest()[:8],16)
                    c+= h&1
                fr.append(c/(len(ws)-1))
            m=max(fr)
            if m>0.72 or min(fr)<0.28:
                best.append((m,min(fr),seed,sep,alg,['%.2f'%x for x in fr]))
best.sort(reverse=True)
print(len(best))
for b in best[:20]: print(b)
