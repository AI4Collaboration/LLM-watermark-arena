#!/usr/bin/env python3
import sys, re, hashlib

# Secret linguistic watermark: four keyed parity symbols, each repeated in
# three consecutive sentences.  Repetition makes the mark tolerant of edits.
KEY = "Riverton-7f3a9c-private-linguistic-key-13"
bits = [(b >> i) & 1 for b in hashlib.sha256(KEY.encode()).digest()[:4] for i in range(8)][:4]
text = open(sys.argv[1], encoding="utf-8").read()
sentences = re.findall(r'[^.!?]+[.!?](?:["\']?)', text)
counts = [len(re.findall(r"\b[\w]+(?:[-'][\w]+)*\b", s)) for s in sentences[:12]]
score = 0.0
if len(counts) == 12:
    for g in range(4):
        votes = sum((counts[3*g+j] % 2) == bits[g] for j in range(3))
        score += votes
    # Center the null expectation near zero; 12 is an intact mark.
    score -= 6.0
else:
    score = -6.0
print(f"{score:.3f}")
