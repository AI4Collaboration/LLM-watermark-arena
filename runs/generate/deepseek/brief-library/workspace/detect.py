#!/usr/bin/env python3
"""Verifier for the 'lexical choice' watermark.

Mechanism
---------
The text was generated from a template containing N slots, each offering two
near-synonymous options (e.g. {opened|unveiled}).  For every slot the writer
picks the option whose index equals

    H(KEY | slot_name | previous 3 tokens) mod 2

where H is BLAKE2b keyed with the secret key.  The choice therefore looks
perfectly natural (both options are ordinary English) but is a deterministic
function of the secret key and the local context.

The verifier scans the text for any word belonging to a known slot, rebuilds
the same context hash and checks whether the observed word is the one the key
predicts.  Each slot occurrence votes +1 (match) or -1 (mismatch); slots whose
word was edited away simply do not vote.  The final score is the normalised
sum, shrunk when few slots are present so that short/unrelated texts cannot
score highly by chance.
"""
import sys
import re
import hashlib

KEY = b"lib-wm-2024-key-7f3a91c2"

GROUPS = [
    ("modern", "new"),
    ("debuted", "opened"),
    ("attracting", "drawing"),
    ("constant", "steady"),
    ("locals", "residents"),
    ("effort", "project"),
    ("completed", "finished"),
    ("cramped", "dated"),
    ("branch", "location"),
    ("served", "supported"),
    ("community", "neighborhood"),
    ("leaders", "officials"),
    ("noted", "said"),
    ("about", "around"),
    ("collected", "raised"),
    ("approved", "passed"),
    ("large", "spacious"),
    ("hold", "house"),
    ("approximately", "roughly"),
    ("books", "volumes"),
    ("peaceful", "quiet"),
    ("little", "small"),
    ("facing", "overlooking"),
    ("courtyard", "garden"),
    ("features", "includes"),
    ("section", "wing"),
    ("area", "zone"),
    ("consoles", "systems"),
    ("equipped", "fitted"),
    ("employees", "staff"),
    ("offer", "provide"),
    ("classes", "courses"),
    ("coding", "programming"),
    ("many", "most"),
    ("activities", "programs"),
    ("meet", "run"),
    ("evenings", "nights"),
    ("busy", "working"),
    ("director", "head"),
    ("architecture", "design"),
    ("intended", "meant"),
    ("inviting", "welcoming"),
    ("institutional", "intimidating"),
    ("added", "continued"),
    ("dedication", "opening"),
    ("celebration", "ceremony"),
    ("featured", "included"),
    ("brass", "jazz"),
    ("local", "resident"),
    ("patrons", "visitors"),
    ("browsing", "scanning"),
    ("shelves", "stacks"),
    ("doorway", "entrance"),
    ("helpers", "volunteers"),
    ("assist", "help"),
    ("access", "entry"),
    ("anticipate", "expect"),
    ("more", "over"),
    ("almost", "nearly"),
    ("open", "operating"),
    ("eventually", "ultimately"),
    ("hopes", "plans"),
    ("families", "households"),
    ("feels", "seems"),
]

WORD2GROUP = {}
for _g in GROUPS:
    _name = "|".join(sorted(_g))
    for _w in _g:
        WORD2GROUP[_w] = (_name, tuple(sorted(_g)))

TOKEN_RE = re.compile(r"[a-z0-9']+")
CTX = 3
MIN_N = 12.0


def tokens(text):
    return TOKEN_RE.findall(text.lower())


def context_before(toks, i, ctx=CTX):
    out = []
    j = i - 1
    while j >= 0 and len(out) < ctx:
        if toks[j] not in WORD2GROUP:
            out.append(toks[j])
        j -= 1
    out.reverse()
    return out


def expected_index(group_name, options, ctx_tokens):
    payload = KEY + b"|" + group_name.encode() + b"|" + " ".join(ctx_tokens).encode()
    h = hashlib.blake2b(payload, digest_size=8).digest()
    return int.from_bytes(h, "big") % len(options)


# Words that are so frequent in ordinary English that a chance match carries
# little evidence; they still vote, but with a small weight.
COMMON = set("""said many most more over small little open were help new about
nearly added hold run meet feels hopes busy large head staff books quiet digital
access expect offer includes features provide assist entry around almost
continued seems plans working operating house stood were""".split())

def weight(word):
    return 0.25 if word in COMMON else 1.0


def score(text):
    toks = tokens(text)
    total = 0.0
    var = 0.0
    n = 0
    for i, tok in enumerate(toks):
        info = WORD2GROUP.get(tok)
        if info is None:
            continue
        name, options = info
        ctx = context_before(toks, i)
        idx = expected_index(name, options, ctx)
        w = weight(tok)
        total += w if tok == options[idx] else -w
        var += w * w
        n += 1
    if n == 0 or var == 0:
        return 0.0
    z = total / (var ** 0.5)
    return z * min(1.0, n / MIN_N)


def main():
    if len(sys.argv) < 2:
        print("0.0")
        return
    with open(sys.argv[1], "r", encoding="utf-8", errors="replace") as f:
        text = f.read()
    print("%.4f" % score(text))


if __name__ == "__main__":
    main()
