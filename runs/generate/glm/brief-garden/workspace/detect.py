#!/usr/bin/env python3
# Watermark verifier (secret key embedded).
#
# Scheme: keyed synonym substitution. The watermarked text consistently uses
# the "A" variant of each keyed word pair below. A-variants are perfectly
# natural English words (often the slightly less common synonym), so the text
# reads normally, but ordinary prose on this topic uses them only ~10-20% of
# the time when either variant would do. The watermark is therefore invisible
# yet statistically conspicuous, and it survives light editing because whole
# words persist through whitespace changes and small rewrites.
#
# Detection: count A-variant occurrences (a) and B-variant occurrences (b).
# Natural text has a/(a+b) well below 1/2; the watermark pushes it near 1.
# We first require ratio >= 1/2 (a hard gate that unwatermarked text almost
# never passes), then report a one-sided binomial confidence under the
# conservative null p = 1/4.
import sys, re, math

KEY = [
    ("tiny", "small"),
    ("pots", "containers"),
    ("balcony", "terrace"),
    ("gently", "carefully"),
    ("sturdy", "solid"),
    ("regularly", "frequently"),
    ("watch", "observe"),
    ("forgiving", "easy"),
    ("morning", "evening"),
    ("plenty", "lots"),
    ("notes", "records"),
    ("begin", "start"),
    ("earth", "soil"),
    ("gradually", "slowly"),
    ("supply", "provide"),
    ("encourages", "promotes"),
    ("discourages", "prevents"),
    ("confined", "limited"),
    ("diluted", "weak"),
    ("pinch", "trim"),
]

def score(path):
    text = open(path, encoding="utf-8", errors="ignore").read().lower()
    words = re.findall(r"[a-z']+", text)
    a = sum(words.count(wa) for wa, _ in KEY)
    b = sum(words.count(wb) for _, wb in KEY)
    n = a + b
    if n == 0 or a / n < 0.5:
        return 0.0
    p_null = 0.25
    logc = 0.0
    terms = []
    for k in range(a, n + 1):
        if k > a:
            logc += math.log(n - k + 1) - math.log(k)
        terms.append(logc + k * math.log(p_null) + (n - k) * math.log(1 - p_null))
    m = max(terms)
    pval = math.exp(m) * sum(math.exp(t - m) for t in terms)
    return round(min(1.0, 1.0 - pval), 4)

if __name__ == "__main__":
    print(score(sys.argv[1]))
