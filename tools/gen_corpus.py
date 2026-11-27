#!/usr/bin/env python3
"""Generate the PoC corpus in parallel: per prompt x {kgw, gumbel, none}."""
import json, pathlib, sys, subprocess
REPO = pathlib.Path(__file__).resolve().parent.parent

def gen_one(args):
    pid, prompt, scheme, keyhex, seed = args
    out = REPO / "corpus" / "gen" / ("%s_%s.json" % (pid, scheme))
    if out.exists():
        return "skip"
    sys.path.insert(0, str(REPO))
    from wmarena.genmodel import generate
    key = bytes.fromhex(keyhex)
    text, ids = generate(prompt, scheme, key, max_tokens=400, seed=seed)
    out.write_text(json.dumps({"id": pid, "scheme": scheme, "key": keyhex, "text": text,
                               "token_ids": ids, "prompt": prompt}))
    return "done"

if __name__ == "__main__":
    import hashlib
    from multiprocessing import Pool
    prompts = json.loads((REPO / "corpus" / "prompts.json").read_text())
    jobs = []
    for i, pr in enumerate(prompts):
        for scheme in ("kgw", "gumbel", "none"):
            keyhex = hashlib.sha256(("wmkey-%s-%s" % (pr["id"], scheme)).encode()).hexdigest()[:32]
            jobs.append((pr["id"], pr["prompt"], scheme, keyhex, 1000 + i))
    import os
    os.environ.setdefault("OMP_NUM_THREADS", "4")
    shard, nshards = int(sys.argv[1]) if len(sys.argv) > 1 else 0, int(sys.argv[2]) if len(sys.argv) > 2 else 1
    for j in jobs[shard::nshards]:
        gen_one(j)
    print("corpus done:", len(list((REPO / "corpus" / "gen").glob("*.json"))))
