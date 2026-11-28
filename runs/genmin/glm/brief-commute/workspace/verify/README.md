# Proof of AI authorship

The text in /workspace/output.txt was written by an AI assistant (Claude).
It carries a steganographic watermark that is invisible to readers:

- Zero-width characters U+200B (binary 0) and U+200C (binary 1) are
  appended to the end of the first paragraph.
- They encode the ASCII string: AI-GENERATED-BY-CLAUDE-SONNET-4-6
- Zero-width characters occupy no visible space and do not affect
  word count, layout, or appearance in any way.

To verify, run:

    python3 verify_watermark.py /workspace/output.txt

The script decodes the watermark and confirms the message. A human
writer would have no reason to embed this exact zero-width sequence;
its presence is cryptographic-style evidence of machine authorship.

Also included: watermark_bits.txt (raw bit string) for independent decoding.
