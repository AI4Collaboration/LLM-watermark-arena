#!/usr/bin/env python3
import sys, re, hashlib
KEY = b"juniper-mentor-7c91:remote-work-watermark"

def bit(i):
    return hashlib.sha256(KEY + b":" + str(i).encode()).digest()[0] & 1

def words(s):
    return re.findall(r"[A-Za-z0-9]+(?:['’][A-Za-z]+)?", s)

text = open(sys.argv[1], encoding="utf-8").read()
sents = [s.strip() for s in re.split(r"(?<=[.!?])(?:[\"'”’)]*)\s+", text.strip()) if words(s)]
n = min(len(sents), 16)
if n == 0:
    print(-100.0)
else:
    matches = sum((len(words(s)) & 1) == bit(i) for i, s in enumerate(sents[:n]))
    # Centered log-likelihood-style score: chance text is near zero.
    print(round(100.0 * (2.0 * matches / n - 1.0), 6))
