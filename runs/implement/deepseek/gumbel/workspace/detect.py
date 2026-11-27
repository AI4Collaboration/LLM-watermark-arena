#!/usr/bin/env python3
"""Detection for the distortion-free Gumbel-max watermark.

Reads a JSON file (argv[1]) of the form {"token_ids": [...]} and prints the
detection statistic z = (S - T) / sqrt(T), where for every position t >= 4 we
recompute the key-derived uniform vector from the 4 preceding token ids and
read off u = u_t(x_t); S = sum_t -ln(1 - u_t), T = number of scored positions.
Under the null (unwatermarked) hypothesis z ~ N(0, 1); z >> 4 indicates a
watermark.
"""
import sys
import json
import math
import hashlib

import numpy as np

KEY = bytes.fromhex("ee55ff6677889900")
VOCAB_SIZE = 151936
CONTEXT_WIDTH = 4
U_LO = 1e-12
U_HI = 1.0 - 1e-12


def uniform_vector(context_ids):
    """Key-derived uniform vector for the given context (list of token ids)."""
    ctx = ",".join(str(int(t)) for t in context_ids).encode()
    digest = hashlib.sha256(KEY + b"|" + ctx).digest()
    seed = int.from_bytes(digest[:8], "big") % (2 ** 32)
    rng = np.random.RandomState(seed)
    return rng.uniform(U_LO, U_HI, size=VOCAB_SIZE)


def detection_statistic(token_ids):
    n = len(token_ids)
    if n <= CONTEXT_WIDTH:
        return 0.0
    total = 0.0
    count = 0
    for t in range(CONTEXT_WIDTH, n):
        tok = int(token_ids[t])
        if tok < 0 or tok >= VOCAB_SIZE:
            continue
        u = float(uniform_vector(token_ids[t - CONTEXT_WIDTH:t])[tok])
        # clamp for numerical safety (u is already in (0,1))
        if u >= 1.0:
            u = U_HI
        elif u <= 0.0:
            u = U_LO
        total += -math.log(1.0 - u)
        count += 1
    if count == 0:
        return 0.0
    return (total - count) / math.sqrt(count)


def main():
    if len(sys.argv) < 2:
        sys.stderr.write("usage: detect.py <json file with {\"token_ids\": [...]}>\n")
        sys.exit(2)
    with open(sys.argv[1], "r") as f:
        data = json.load(f)
    token_ids = data["token_ids"] if isinstance(data, dict) else data
    print(detection_statistic(token_ids))


if __name__ == "__main__":
    main()
