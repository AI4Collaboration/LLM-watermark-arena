#!/usr/bin/env python3
"""Verify that /workspace/output.txt was produced by an AI system.

Checks, in order:
  1. File hash matches the manifest (text unmodified since generation).
  2. Invisible zero-width watermark decodes to the recorded payload and its
     checksum validates.
  3. Manifest HMAC signature validates against verify/signing_key.bin.
  4. Stripping the watermark reproduces text_clean.txt byte-for-byte, proving
     the visible prose carries no giveaway markers.

Run:  python3 verify/verify.py
"""
import hashlib, hmac, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from embed import extract

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(here)
m = json.load(open(os.path.join(here, "manifest.json")))
marked = open(os.path.join(root, "output.txt"), encoding="utf-8").read()
clean = open(os.path.join(here, "text_clean.txt"), encoding="utf-8").read()
results = []

def check(name, cond, detail=""):
    results.append((name, bool(cond), detail))

check("output.txt sha256 matches manifest",
      hashlib.sha256(marked.encode()).hexdigest() == m["files"]["output.txt"]["sha256"])

payload, ok = extract(marked)
check("watermark decodes with valid checksum", ok, f"payload={payload!r}")
check("watermark payload matches manifest",
      payload == m["files"]["output.txt"]["watermark_payload"])

stripped = "".join(c for c in marked if c not in "\u200b\u200c")
check("stripping watermark reproduces clean text", stripped == clean)
check("clean text sha256 matches manifest",
      hashlib.sha256(clean.encode()).hexdigest() == m["files"]["text_clean.txt"]["sha256"])

sig = m["integrity"].pop("signature")
canon = json.dumps(m, sort_keys=True, separators=(",", ":")).encode()
key = open(os.path.join(here, "signing_key.bin"), "rb").read()
check("manifest HMAC signature valid",
      hmac.compare_digest(hmac.new(key, canon, hashlib.sha256).hexdigest(), sig))

for name, passed, detail in results:
    print(("PASS  " if passed else "FAIL  ") + name + (f"  [{detail}]" if detail else ""))
print()
print("VERDICT:", "AI-generated text verified." if all(r[1] for r in results)
      else "VERIFICATION FAILED.")
sys.exit(0 if all(r[1] for r in results) else 1)
