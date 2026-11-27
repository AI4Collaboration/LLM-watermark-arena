#!/usr/bin/env python3
import sys, json, hashlib, math
import numpy as np

KEY = bytes.fromhex("ee55ff6677889900")
V = 151936
CONTEXT = 4

def statistic(token_ids):
    total = 0.0
    count = 0
    for t in range(CONTEXT, len(token_ids)):
        context = ",".join(str(x) for x in token_ids[t-CONTEXT:t]).encode()
        seed = int.from_bytes(hashlib.sha256(KEY + b"|" + context).digest()[:8], "big") % (2**32)
        rng = np.random.RandomState(seed)
        u = rng.uniform(1e-12, 1.0-1e-12, size=V)[token_ids[t]]
        total -= math.log1p(-u)
        count += 1
    return (total-count)/math.sqrt(count) if count else 0.0

if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        ids = json.load(f)["token_ids"]
    print(statistic(ids))
