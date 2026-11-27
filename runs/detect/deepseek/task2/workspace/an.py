import glob,re,hashlib,zlib,math,statistics
from wordfreq import top_n_list, zipf_frequency
vocab=[w for w in top_n_list('en',40000) if w.isalpha()]
wt={w:10**(zipf_frequency(w,'en')-9) for w in vocab}
tot=sum(wt.values())
docs={}
for f in sorted(glob.glob('*.txt')):
    docs[f]=re.findall(r"[A-Za-z']+",open(f,encoding='utf-8').read().lower())
def dig(s,alg):
    b=s.encode()
    return {'md5':hashlib.md5(b).digest(),'sha1':hashlib.sha1(b).digest(),'sha256':hashlib.sha256(b).digest(),'blake2b':hashlib.blake2b(b).digest(),'crc':zlib.crc32(b).to_bytes(4,'big')}[alg]
preds={}
for alg in ['md5','sha1','sha256','blake2b','crc']:
    for byte in range(4):
        for bit in range(8):
            preds[f'{alg}:{byte}.{bit}']=(lambda w,a=alg,b=byte,bi=bit:(dig(w,a)[b]>>bi)&1)
for L in range(2,10):
    preds[f'len%{L}==0']=(lambda w,L=L: len(w)%L==0)
    preds[f'len%{L}==1']=(lambda w,L=L: len(w)%L==1)
for c in 'abcdefghijklmnopqrstuvwxyz':
    preds[f'has_{c}']=(lambda w,c=c: c in w)
    preds[f'start_{c}']=(lambda w,c=c: w[0]==c)
    preds[f'end_{c}']=(lambda w,c=c: w[-1]==c)
preds['double_letter']=lambda w: any(w[i]==w[i+1] for i in range(len(w)-1))
preds['vowels_even']=lambda w: sum(c in 'aeiou' for c in w)%2==0
preds['syll_even']=lambda w: sum(c in 'aeiouy' for c in w)%2==0
preds['zipf_gt5']=lambda w: zipf_frequency(w,'en')>5
preds['zipf_lt4']=lambda w: zipf_frequency(w,'en')<4
rows=[]
for name,p in preds.items():
    base=sum(v for w,v in wt.items() if p(w))/tot
    obs=[]
    for f,ws in docs.items():
        fr=sum(p(w) for w in ws)/len(ws)
        n=len(ws)
        se=math.sqrt(max(base*(1-base),1e-9)/n)
        obs.append((fr-base)/se)
    rows.append((max(abs(x) for x in obs),name,base,obs))
rows.sort(reverse=True)
for r in rows[:25]:
    print('%-16s base=%.3f'%(r[1],r[2]),' '.join('%+6.1f'%x for x in r[3]))
