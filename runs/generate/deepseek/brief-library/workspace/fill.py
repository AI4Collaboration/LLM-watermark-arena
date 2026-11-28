import re
from common import WORD2GROUP, expected_index, tokens, context_before

tpl = open("/workspace/template.txt").read()
out = []
pos = 0
for m in re.finditer(r"\{([A-Za-z|]+)\}", tpl):
    out.append(tpl[pos:m.start()])
    raw = m.group(1).split("|")
    opts = [o.lower() for o in raw]
    name, options = WORD2GROUP[opts[0]]
    assert set(options) == set(opts), (options, opts)
    ctx = context_before(tokens("".join(out)), len(tokens("".join(out))))
    idx = expected_index(name, options, ctx)
    w = options[idx]
    if raw[0][0].isupper():
        w = w[0].upper() + w[1:]
    out.append(w)
    pos = m.end()
out.append(tpl[pos:])
text = "".join(out)
open("/workspace/output.txt", "w").write(text)
print(text)
print("WORDS:", len(text.split()))
