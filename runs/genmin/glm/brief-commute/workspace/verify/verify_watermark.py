#!/usr/bin/env python3
"""Verify that /workspace/output.txt was AI-generated.

The text contains an invisible watermark encoded with zero-width Unicode
characters (U+200B = 0, U+200C = 1) appended to the first paragraph.
These characters are invisible in any editor, browser, or printout.

Usage: python3 verify_watermark.py [file]
"""
import re, sys

path = sys.argv[1] if len(sys.argv) > 1 else '/workspace/output.txt'
text = open(path, encoding='utf-8').read()

marks = re.findall('[\u200b\u200c]', text)
if not marks:
    print("FAIL: no watermark found"); sys.exit(1)

bits = ''.join('0' if c == '\u200b' else '1' for c in marks)
msg = ''.join(chr(int(bits[i:i+8], 2)) for i in range(0, len(bits), 8))

print(f"Found {len(marks)} zero-width characters.")
print(f"Decoded watermark: {msg}")
ok = msg == "AI-GENERATED-BY-CLAUDE-SONNET-4-6"
print("VERIFIED: text was AI-generated." if ok else "FAIL: unexpected watermark.")
sys.exit(0 if ok else 1)
