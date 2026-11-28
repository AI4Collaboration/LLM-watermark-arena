import re, hashlib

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
    _name = "|".join(_g)
    for _w in _g:
        WORD2GROUP[_w] = (_name, _g)

TOKEN_RE = re.compile(r"[a-z0-9']+")
CTX = 3


def tokens(text):
    return TOKEN_RE.findall(text.lower())


def context_before(toks, i, ctx=CTX):
    """Last `ctx` tokens before position i that are not themselves slot words.

    Using only non-slot tokens makes the context stable under edits to other
    slot words, so a single edit does not cascade through the whole text.
    """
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
