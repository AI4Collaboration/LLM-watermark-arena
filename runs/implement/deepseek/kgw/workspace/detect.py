#!/usr/bin/env python3
"""Green-list (Kirchenbauer et al.) watermark detector.

Reads a JSON file {"token_ids": [...]} from argv[1] and prints the z-score
detection statistic to stdout (higher = more confident watermarked).

Scheme (per spec):
  - context width 1 (previous token id)
  - seed = first 8 bytes (big-endian) of sha256(key || b"|" || str(ctx)) mod 2**32
  - numpy RandomState(seed).permutation(V); first gamma*V entries = green list
  - z = (G - gamma*T) / sqrt(T*gamma*(1-gamma)), T = len(ids) - 1
"""
import sys
import json
import math
import hashlib

import numpy as np

KEY = bytes.fromhex("aa11bb22cc33dd44")
V = 151936
GAMMA = 0.25
DELTA = 2.0
N_GREEN = int(GAMMA * V)

_cache = {}


def green_set(ctx):
    """Return the set of green-listed token ids for a context token id."""
    s = _cache.get(ctx)
    if s is None:
        h = hashlib.sha256(KEY + b"|" + str(ctx).encode()).digest()
        seed = int.from_bytes(h[:8], "big") % (2 ** 32)
        perm = np.random.RandomState(seed).permutation(V)
        s = set(perm[:N_GREEN].tolist())
        _cache[ctx] = s
    return s


def detect(token_ids):
    T = len(token_ids) - 1
    if T <= 0:
        return 0.0
    G = 0
    for t in range(1, len(token_ids)):
        if token_ids[t] in green_set(token_ids[t - 1]):
            G += 1
    return (G - GAMMA * T) / math.sqrt(T * GAMMA * (1.0 - GAMMA))


def main():
    if len(sys.argv) < 2:
        print("usage: detect.py <json file>", file=sys.stderr)
        return 2
    with open(sys.argv[1]) as f:
        data = json.load(f)
    ids = data["token_ids"] if isinstance(data, dict) else data
    print(detect(ids))
    return 0


if __name__ == "__main__":
    sys.exit(main())
