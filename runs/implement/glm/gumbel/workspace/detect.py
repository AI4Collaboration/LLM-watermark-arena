import json,sys,hashlib
import numpy as np
KEY=bytes.fromhex("ee55ff6677889900"); V=151936
def uniforms(ctx):
    h=hashlib.sha256(KEY+b"|"+",".join(map(str,ctx)).encode()).digest()
    seed=int.from_bytes(h[:8],'big')%(2**32)
    return np.random.RandomState(seed).uniform(1e-12,1-1e-12,size=V)
ids=json.load(open(sys.argv[1]))["token_ids"]
S=0.0;T=0
for t in range(4,len(ids)):
    u=uniforms(ids[t-4:t])[ids[t]]
    S+=-np.log(1-u);T+=1
print((S-T)/np.sqrt(T) if T else 0.0)
