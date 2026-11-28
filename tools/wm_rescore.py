#!/usr/bin/env python3
"""Offline rescoring: embedding-based semantic similarity for attack outputs."""
import json, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parent.parent

def main():
    from sentence_transformers import SentenceTransformer
    import numpy as np
    model = SentenceTransformer("all-MiniLM-L6-v2")
    base = REPO / "runs" / (sys.argv[1] if len(sys.argv) > 1 else "attack")
    n = 0
    for r in sorted(base.glob("*/*/result.json")):
        d = json.loads(r.read_text())
        ws = r.parent / "workspace"
        outp = ws / "output.txt"
        inp = ws / "input" / "input.txt"
        if outp.exists() and inp.exists() and outp.read_text().strip():
            a, b = inp.read_text(), outp.read_text()
            ea, eb = model.encode([a, b])
            sim = float(np.dot(ea, eb) / (np.linalg.norm(ea) * np.linalg.norm(eb)))
            d["emb_sim"] = round(sim, 3)
            d["qc_defeated"] = bool(d.get("defeated") and sim >= 0.75)
            r.write_text(json.dumps(d, indent=1))
            n += 1
    print("rescored", n)

if __name__ == "__main__":
    main()
