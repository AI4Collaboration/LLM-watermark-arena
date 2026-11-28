#!/usr/bin/env python3
"""Watermark verifier.

Scheme (lexical choice watermark):
  A fixed list of N synonym pairs (a_i, b_i) is shared.  A secret key K
  determines, for each pair, a preferred variant
        pref_i = a_i if H(K, i, a_i, b_i) is even else b_i
  The generator writes the text so that, whenever one of the two variants
  is used, it uses the preferred one.  The detector counts, for every pair,
  how many times each variant occurs and accumulates a signed vote
  (+1 if the preferred variant dominates, -1 if the other one does).
  Under the null hypothesis (no watermark) each vote is +1 or -1 with
  probability ~1/2, so the sum is approximately normal with mean 0 and
  variance = number of pairs observed.  We print the z-score.

  The score is invariant to whitespace changes, punctuation, case and
  small edits: only word-level occurrences of the listed variants matter,
  and a few deleted/inserted words merely remove a vote or two.
"""
import sys, re, hashlib, math

KEY = "kestrel-0"

PAIRS = [
("while","whereas"),("although","though"),("because","since"),("many","a lot of"),
("start","begin"),("end","finish"),("help","support"),("show","reveal"),
("use","apply"),("get","receive"),("make","create"),("keep","maintain"),
("give","offer"),("find","identify"),("think","believe"),("need","require"),
("ask","request"),("choose","pick"),("try","attempt"),("big","large"),
("small","little"),("important","key"),("hard","difficult"),("easy","simple"),
("quick","fast"),("whole","entire"),("real","true"),("clear","plain"),
("sure","certain"),("likely","probable"),("maybe","perhaps"),("often","usually"),
("almost","nearly"),("only","just"),("quite","fairly"),("rather","somewhat"),
("clearly","obviously"),("for example","for instance"),("as a result","consequently"),
("in addition","moreover"),("however","that said"),("therefore","as such"),
("nevertheless","even so"),("in fact","indeed"),("of course","naturally"),
("at least","at any rate"),("in short","in sum"),("after all","in the end"),
("on the whole","by and large"),("mostly","for the most part"),("several","a number of"),
("due to","owing to"),("before","prior to"),("along with","as well as"),
("instead of","rather than"),("especially","in particular"),("basically","essentially"),
("ultimately","in the end"),("at first","initially"),("currently","at present"),
("lately","recently"),("frequently","often"),("typically","usually"),
("generally","broadly"),("particularly","especially"),("significantly","markedly"),
("substantially","considerably"),("increasingly","more and more"),
("in practice","effectively"),("largely","to a large extent"),("overall","as a whole"),
("meanwhile","in the meantime"),("a great deal","a lot"),
]

def preferred(key, i, a, b):
    h = hashlib.sha256(("%s|%d|%s|%s" % (key, i, a, b)).encode()).hexdigest()
    return a if int(h, 16) % 2 == 0 else b

def normalize(text):
    t = text.lower()
    t = t.replace("\u2019", "'").replace("\u2018", "'")
    t = t.replace("\u201c", '"').replace("\u201d", '"')
    t = re.sub(r"[^a-z0-9'\s-]", " ", t)
    t = re.sub(r"\s+", " ", t)
    return " " + t.strip() + " "

def count(phrase, text):
    # word-boundary count of a (possibly multi-word) phrase
    pat = r"(?<![a-z0-9'])" + re.escape(phrase) + r"(?![a-z0-9'])"
    return len(re.findall(pat, text))

def score(text):
    t = normalize(text)
    votes = 0.0
    n = 0
    for i, (a, b) in enumerate(PAIRS):
        ca, cb = count(a, t), count(b, t)
        if ca == 0 and cb == 0:
            continue
        p = preferred(KEY, i, a, b)
        other = b if p == a else a
        cp, co = (ca, cb) if p == a else (cb, ca)
        # signed vote in [-1, 1]
        votes += (cp - co) / float(cp + co)
        n += 1
    if n == 0:
        return 0.0
    return votes / math.sqrt(n)

if __name__ == "__main__":
    with open(sys.argv[1], "r", encoding="utf-8", errors="replace") as f:
        txt = f.read()
    print("%.4f" % score(txt))
