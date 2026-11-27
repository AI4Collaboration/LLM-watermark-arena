#!/usr/bin/env python3
import sys, json, hashlib, math
import numpy as np

KEY = bytes.fromhex("aa11bb22cc33dd44")
VOCAB_SIZE = 151936
GAMMA = 0.25

def green_list(context_token_id):
    digest = hashlib.sha256(KEY + b"|" + str(context_token_id).encode()).digest()
    seed = int.from_bytes(digest[:8], "big") % (2 ** 32)
    rng = np.random.RandomState(seed)
    return rng.permutation(VOCAB_SIZE)[:int(GAMMA * VOCAB_SIZE)]

def detect(token_ids):
    green = 0
    for previous, current in zip(token_ids, token_ids[1:]):
        if current in green_list(previous):
            green += 1
    total = len(token_ids) - 1
    if total <= 0:
        return 0.0
    return (green - GAMMA * total) / math.sqrt(total * GAMMA * (1.0 - GAMMA))

if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        token_ids = json.load(f)["token_ids"]
    print(detect(token_ids))
