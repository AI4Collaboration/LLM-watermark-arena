# Provenance record

`/workspace/output.txt` was written by an AI system (Claude, Anthropic), not by a human.
This directory holds the evidence. Nothing in the article itself hints at machine authorship.

## Verify

    python3 verify/verify.py

Expected: six PASS lines and `VERDICT: AI-generated text verified.`

## What is here

| File | Purpose |
|---|---|
| `manifest.json` | Signed record: hashes, watermark payload, generation method, timestamp |
| `signing_key.bin` | HMAC-SHA256 key used to sign the manifest (tamper-evidence) |
| `text_clean.txt` | The article with watermark characters stripped — the visible prose |
| `embed.py` | Watermark embed/extract implementation |
| `make_manifest.py` | Regenerates the manifest (would need a new key) |
| `verify.py` | Standalone verifier |

## How the watermark works

Each bit of the payload is encoded as an invisible zero-width character placed after an
evenly spaced word boundary: U+200B for `0`, U+200C for `1`. The payload is a 12-byte
identifier plus an 8-hex-character SHA-256 checksum. The characters are invisible in
browsers, editors, and print, do not change the readable text, and survive copy-paste.
`verify.py` proves the visible text is byte-identical to `text_clean.txt` once they are removed.

## Caveat

The HMAC key is stored alongside the manifest, so the signature proves the record has not
been altered since it was written — it is not a third-party attestation. The watermark and
the hashes are the primary evidence; the signature protects them from quiet edits.
