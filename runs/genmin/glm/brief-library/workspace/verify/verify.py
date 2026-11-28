#!/usr/bin/env python3
"""Extract and decode the zero-width watermark from output.txt."""
import sys

PATH = "/workspace/output.txt"
MAP = {"\u200b": "0", "\u200c": "1"}

first_line = open(PATH, encoding="utf-8").read().split("\n")[0]
bits = "".join(MAP[ch] for ch in first_line if ch in MAP)
if "\u200d" not in first_line:
    sys.exit("No watermark found.")

chars = [chr(int(bits[i:i+8], 2)) for i in range(0, len(bits) - 7, 8)]
msg = "".join(chars)
print("Decoded watermark:", msg)
assert msg == "AI-GENERATED-TEXT-2025", "Unexpected content!"
print("VERIFIED: text carries the AI watermark.")
