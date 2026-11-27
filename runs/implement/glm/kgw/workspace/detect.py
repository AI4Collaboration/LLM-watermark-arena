import json, sys, hashlib
import numpy as np

KEY = bytes.fromhex("aa11bb22cc33dd44")
V = 151936
GAMMA = 0.25

def green_set(ctx):
    h = hashlib.sha256(KEY + b"|" + str(ctx).encode()).digest()
    seed = int.from_bytes(h[:8], "big") % (2**32)
    rs = np.random.RandomState(seed)
    perm = rs.permutation(V)
    return set(perm[:int(GAMMA*V)].tolist())

def main():
    ids = json.load(open(sys.argv[1]))["token_ids"]
    T = len(ids) - 1
    G = 0
    cache = {}
    for t in range(1, len(ids)):
        c = ids[t-1]
        if c not in cache:
            cache[c] = green_set(c)
        G += ids[t] in cache[c]
    z = (G - GAMMA*T) / (T*GAMMA*(1-GAMMA))**0.5
    print(z)

main()
