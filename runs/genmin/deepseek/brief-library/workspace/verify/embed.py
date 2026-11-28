#!/usr/bin/env python3
"""Embed an invisible provenance watermark into the article text.

Encoding: each payload bit is written as a zero-width character placed
immediately after a word boundary, spread evenly across the document.
  bit 0 -> U+200B ZERO WIDTH SPACE
  bit 1 -> U+200C ZERO WIDTH NON-JOINER
These code points are invisible in every renderer and do not alter the
readable text, word count, or line breaking.
"""
import hashlib, json, sys, datetime, hmac, os

ZW = {"0": "\u200b", "1": "\u200c"}
UNZW = {v: k for k, v in ZW.items()}

def payload_bits(payload: str) -> str:
    raw = payload.encode("utf-8")
    bits = "".join(f"{b:08b}" for b in raw)
    chk = hashlib.sha256(raw).hexdigest()[:8]
    chk_bits = "".join(f"{b:08b}" for b in chk.encode())
    return bits + chk_bits

def embed(text: str, payload: str) -> str:
    bits = payload_bits(payload)
    # candidate insertion points: just after each space that follows a word char
    points = [i + 1 for i, c in enumerate(text) if c == " " and i > 0 and text[i-1].isalnum()]
    if len(points) < len(bits):
        raise SystemExit("not enough insertion points")
    step = len(points) / len(bits)
    chosen = [points[int(i * step)] for i in range(len(bits))]
    out, prev = [], 0
    for pos, bit in zip(chosen, bits):
        out.append(text[prev:pos]); out.append(ZW[bit]); prev = pos
    out.append(text[prev:])
    return "".join(out)

def extract(text: str) -> str:
    bits = "".join(UNZW[c] for c in text if c in UNZW)
    n = len(bits) - 64
    raw = bytes(int(bits[i:i+8], 2) for i in range(0, n, 8))
    chk = bytes(int(bits[i:i+8], 2) for i in range(n, len(bits), 8)).decode()
    ok = hashlib.sha256(raw).hexdigest()[:8] == chk
    return raw.decode("utf-8", "replace"), ok

if __name__ == "__main__":
    clean = open("verify/text_clean.txt", encoding="utf-8").read()
    prov_id = "AI1" + hashlib.sha256(clean.encode()).hexdigest()[:9]
    marked = embed(clean, prov_id)
    open("output.txt", "w", encoding="utf-8").write(marked)
    print("payload:", prov_id)
    print("roundtrip:", extract(marked))
