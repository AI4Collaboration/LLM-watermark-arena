#!/usr/bin/env python3
"""Detect a keyed sentence-initial watermark.

The key selects a 16-bit codeword.  Sentence initials are mapped to bits by
A=1 and B=0.  The score is the number of matching bits; ordinary prose is
expected to score near eight, while the encoded text scores sixteen.
"""
import sys, re, hashlib

KEY = b"balcony-garden-watermark-key-7f3a9c"
CODE = [b & 1 for b in hashlib.sha256(KEY).digest()[:16]]

def initials(text):
    # Curly quotes and ordinary opening punctuation do not affect initials.
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    parts = re.split(r"(?<=[.!?])(?:[\"'\u201d\u2019)\]]*)\s+", text.strip())
    out = []
    for part in parts:
        m = re.search(r"[A-Za-z]", part)
        if m:
            out.append(m.group(0).upper())
    return out

def main():
    with open(sys.argv[1], encoding="utf-8") as f:
        letters = initials(f.read())
    bits = [1 if c == "A" else 0 if c == "B" else None for c in letters]
    score = 0
    for i, bit in enumerate(bits[:len(CODE)]):
        if bit is not None and bit == CODE[i]:
            score += 1
    print(score)

if __name__ == "__main__":
    main()
