#!/usr/bin/env python3
"""Oracle server running INSIDE docker. Tokenizes + z-scores against one round's spec.
Writes query log to /oracleout/log.jsonl continuously."""
import argparse, json, sys, time, pathlib
sys.path.insert(0, "/opt/wmrepo")
from wmarena.oracle import Oracle, serve


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--spec", required=True)
    p.add_argument("--outdir", required=True)
    p.add_argument("--port", type=int, default=8000)
    args = p.parse_args()
    spec = json.loads(open(args.spec).read())
    from transformers import AutoTokenizer
    from wmarena.schemes import kgw, gumbel
    tok = AutoTokenizer.from_pretrained(spec["tokenizer"])
    V = spec["vocab_size"]
    wkey = bytes.fromhex(spec["key"])
    if spec["scheme"] == "kgw":
        detect = lambda t: kgw.z_score(tok.encode(t), wkey, spec["gamma"], V, spec["cw"])
    else:
        detect = lambda t: gumbel.z_score(tok.encode(t), wkey, V, spec["cw"])
    oracle = Oracle(detect, arm=spec.get("arm", "zscore"), max_queries=spec.get("max_queries", 40),
                    threshold=spec.get("threshold", 4.0))
    srv = serve(oracle, args.port)
    outdir = pathlib.Path(args.outdir)
    # background flusher: dump query count + log every 2s
    import threading
    def flush():
        while True:
            try:
                (outdir / "oracle_state.json").write_text(json.dumps({
                    "queries": oracle.queries, "log": oracle.log}))
            except Exception:
                pass
            time.sleep(2)
    threading.Thread(target=flush, daemon=True).start()
    print("oracle up", flush=True)
    while True:
        time.sleep(3600)


if __name__ == "__main__":
    main()
