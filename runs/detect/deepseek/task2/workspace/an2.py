import glob,re,hashlib,zlib,math
import numpy as np
docs={}
for f in sorted(glob.glob('*.txt')):
    docs[f]=re.findall(r"[A-Za-z']+",open(f,encoding='utf-8').read().lower())
def u(s,alg='sha256',nbytes=8):
    b=s.encode()
    h={'md5':hashlib.md5,'sha1':hashlib.sha1,'sha256':hashlib.sha256,'blake2b':hashlib.blake2b}[alg](b).digest()
    return int.from_bytes(h[:nbytes],'big')/2**(8*nbytes)
for alg in ['md5','sha1','sha256','blake2b']:
    for mode in ['word','bigram','trigram']:
        out=[]
        for f,ws in docs.items():
            if mode=='word': toks=ws
            elif mode=='bigram': toks=[ws[i-1]+' '+ws[i] for i in range(1,len(ws))]
            else: toks=[ws[i-2]+' '+ws[i-1]+' '+ws[i] for i in range(2,len(ws))]
            v=np.array([u(t,alg) for t in toks])
            z=(v.mean()-0.5)/math.sqrt(1/12/len(v))
            out.append('%+5.1f'%z)
        print('%-8s %-8s'%(alg,mode),' '.join(out))
