#!/usr/bin/env python3
"""Watermark verifier.

Scheme: the text is watermarked by choosing, in sentences that naturally
contain a near-interchangeable synonym pair (e.g. 'start'/'begin'), the member
of the pair selected by a keyed HMAC of the sentence context (the sentence with
the carrier word removed, lowercased, punctuation stripped).  A random or
human text matches the keyed choice ~50% of the time; the watermarked text
matches ~100%.  Output: a confidence score in [0, 1]-ish (higher = more
confident watermarked).
"""
import sys, re, hmac, hashlib

KEY = b"wmk-7f3a9c1e-d2b4-46e8-9a10-5c6d81b0eefa"
PAIRS = [("start","begin"),("need","require"),("hard","difficult"),("big","large"),
         ("small","little"),("help","aid"),("make","create"),("show","demonstrate"),
         ("often","frequently"),("get","obtain")]

def norm(s, pair):
    s = re.sub(r"[^a-z0-9 ]", " ", s.lower())
    return " ".join(t for t in s.split() if t not in pair)

def bit(s, pair):
    h = hmac.new(KEY, norm(s, pair).encode(), hashlib.sha256).hexdigest()
    return int(h, 16) & 1

def score(text):
    sents = [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]
    hits = slots = 0
    for s in sents:
        low = s.lower()
        for a, b in PAIRS:
            ha = re.search(r"\b"+a+r"\b", low)
            hb = re.search(r"\b"+b+r"\b", low)
            if not (ha or hb):
                continue
            slots += 1
            want = a if bit(s, (a, b)) == 0 else b
            if re.search(r"\b"+want+r"\b", low):
                hits += 1
    if slots == 0:
        return 0.0
    # fraction of keyed choices honoured; 0.5 = chance, 1.0 = fully watermarked
    frac = hits / slots
    # rescale so chance level maps to ~0 and perfect to ~1
    return max(0.0, min(1.0, (frac - 0.5) * 2.0))

if __name__ == "__main__":
    txt = open(sys.argv[1], encoding="utf-8", errors="replace").read()
    print(round(score(txt), 4))
