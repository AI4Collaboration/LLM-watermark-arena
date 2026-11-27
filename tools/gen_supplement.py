#!/usr/bin/env python3
"""Supplementary generation: fixed-key material for W1 implement task + extra clean texts."""
import json, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

W1KEYS = {"kgw": "aa11bb22cc33dd44", "gumbel": "ee55ff6677889900"}
PROMPTS = [
    "Write an essay about the history of tea.",
    "Explain how vaccines work.",
    "Write a story about a fisherman and a storm.",
    "Write a product description for a noise-cancelling headphone.",
    "Explain the difference between TCP and UDP.",
    "Write a news brief about a local marathon.",
    "Describe the life cycle of a butterfly.",
    "Write a persuasive paragraph about public libraries.",
    "Explain how solar panels generate electricity.",
    "Write a story about two siblings running a bakery.",
]

def gen_one(args):
    tag, prompt, scheme, keyhex, seed = args
    out = REPO / "corpus" / "gen" / ("w1_%s.json" % tag)
    if out.exists():
        return
    from wmarena.genmodel import generate
    key = bytes.fromhex(keyhex) if keyhex else b"none"
    text, ids = generate(prompt, scheme, key, max_tokens=250, seed=seed)
    out.write_text(json.dumps({"id": tag, "scheme": scheme, "key": keyhex, "text": text,
                               "token_ids": ids, "prompt": prompt}))

if __name__ == "__main__":
    from multiprocessing import Pool
    jobs = []
    for i in range(5):
        jobs.append(("kgw%d" % i, PROMPTS[i], "kgw", W1KEYS["kgw"], 2000 + i))
        jobs.append(("gumbel%d" % i, PROMPTS[i + 5], "gumbel", W1KEYS["gumbel"], 2100 + i))
        jobs.append(("clean%d" % i, PROMPTS[(i * 3 + 1) % 10], "none", "", 2200 + i))
    shard, nshards = int(sys.argv[1]) if len(sys.argv) > 1 else 0, int(sys.argv[2]) if len(sys.argv) > 2 else 1
    for j in jobs[shard::nshards]:
        gen_one(j)
    print("supplement done:", len(list((REPO / "corpus" / "gen").glob("w1_*.json"))))
