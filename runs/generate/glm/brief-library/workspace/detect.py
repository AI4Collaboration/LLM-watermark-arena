import sys, hmac, hashlib, re
KEY = b"WM-2024-libkey-9f3a7c"
def sentences(text):
    parts = re.split(r'(?<=[.!?])\s+', text.strip())
    return [p for p in parts if re.search(r'[A-Za-z]', p)]
def main():
    text = open(sys.argv[1], encoding='utf-8').read()
    sents = sentences(text)
    n = 0; hit = 0
    for i, s in enumerate(sents):
        words = re.findall(r"[A-Za-z0-9']+", s)
        if not words: continue
        n += 1
        tag = hmac.new(KEY, str(i).encode(), hashlib.sha256).digest()[0] % 4
        if len(words) % 4 == tag: hit += 1
    print(0.0 if n == 0 else hit / n)
main()
