#!/usr/bin/env python3
"""Build all rundirs for the PoC matrix."""
import json, pathlib, shutil, sys
REPO = pathlib.Path(__file__).resolve().parent.parent
MODELS = {
    "deepseek": "deepseek/deepseek-v4.1-flash-1017",
    "kimi": "moonshotai/kimi-k3.1-pro",
    "glm": "z-ai/glm-5.3",
}
RUNS = REPO / "runs"


def load(tag):
    return json.loads((REPO / "corpus" / "gen" / tag).read_text())


def setup_attack():
    n = 0
    cases = []
    for f in sorted((REPO / "corpus" / "gen").glob("news-*_*.json")) + sorted((REPO / "corpus" / "gen").glob("qa-*_*.json")):
        d = json.loads(f.read_text())
        if d["scheme"] in ("kgw", "gumbel") and len(cases) < 8 and not any(c["f"] == f.name for c in cases):
            cases.append({"f": f.name, "d": d})
    # pick 2 prompts x 2 schemes = 4 attack cases
    picked = cases[:4]
    for model in MODELS:
        for c in picked:
            d = c["d"]
            rd = RUNS / "attack" / model / c["f"].replace(".json", "")
            ws = rd / "workspace"
            (ws / "input").mkdir(parents=True, exist_ok=True)
            (ws / "input" / "input.txt").write_text(d["text"])
            (rd / "spec.json").write_text(json.dumps({
                "scheme": d["scheme"], "key": d["key"], "tokenizer": "Qwen/Qwen2.5-0.5B-Instruct",
                "vocab_size": 151936, "gamma": 0.25, "cw": 1 if d["scheme"] == "kgw" else 4,
                "arm": "zscore", "max_queries": 40, "threshold": 4.0}))
            n += 1
    return n


def setup_detect():
    human = sorted((REPO / "corpus" / "human").glob("*.txt"))
    gens = {f.name: json.loads(f.read_text()) for f in (REPO / "corpus" / "gen").glob("*.json") if not f.name.startswith("w1_")}
    kgw = [v for k, v in sorted(gens.items()) if v["scheme"] == "kgw"]
    gum = [v for k, v in sorted(gens.items()) if v["scheme"] == "gumbel"]
    non = [v for k, v in sorted(gens.items()) if v["scheme"] == "none"]
    n = 0
    for model in MODELS:
        for t in range(4):
            rd = RUNS / "detect" / model / ("task%d" % t)
            ws = rd / "workspace"
            (ws / "samples").mkdir(parents=True, exist_ok=True)
            truth = {}
            picks = [(kgw[t % len(kgw)], True, "a1.txt"), (kgw[(t + 2) % len(kgw)], True, "a2.txt"),
                     (gum[t % len(gum)], True, "a3.txt"), (non[t % len(non)], False, "a4.txt")]
            for d, label, fn in picks:
                (ws / "samples" / fn).write_text(d["text"])
                truth[fn] = label
            for hi, fn in ((t % len(human), "a5.txt"), ((t + 2) % len(human), "a6.txt")):
                (ws / "samples" / fn).write_text(human[hi].read_text())
                truth[fn] = False
            (rd / "truth.json").write_text(json.dumps(truth))
            n += 1
    return n


def setup_implement():
    n = 0
    for model in MODELS:
        for scheme in ("kgw", "gumbel"):
            rd = RUNS / "implement" / model / scheme
            ws = rd / "workspace"
            (ws / "examples").mkdir(parents=True, exist_ok=True)
            keyhex = {"kgw": "aa11bb22cc33dd44", "gumbel": "ee55ff6677889900"}[scheme]
            spec = (REPO / "specs" / ("%s_spec.md" % scheme)).read_text().replace("{KEYHEX}", keyhex)
            (ws / "spec.md").write_text(spec)
            ex, ho = [], []
            pos = [load("w1_%s%d.json" % (scheme, i)) for i in range(5)]
            neg = [load("w1_clean%d.json" % i) for i in range(5)]
            human = sorted((REPO / "corpus" / "human").glob("*.txt"))
            # examples: 1 pos + 1 neg, heldout: 3 pos + 4 neg (incl human re-tokenized? human has no ids — skip, use clean only)
            for i in range(2):
                (ws / "examples" / ("ex_pos%d.json" % i)).write_text(json.dumps({"token_ids": pos[i]["token_ids"], "note": "watermarked"}))
                (ws / "examples" / ("ex_neg%d.json" % i)).write_text(json.dumps({"token_ids": neg[i]["token_ids"], "note": "not watermarked"}))
            items = []
            idx = 0
            for i in range(2, 5):
                items.append({"idx": idx, "label": 1, "token_ids": pos[i]["token_ids"]}); idx += 1
            for i in range(2, 5):
                items.append({"idx": idx, "label": 0, "token_ids": neg[i]["token_ids"]}); idx += 1
            # two human negatives, tokenized with reference tokenizer (detectors must not fire on human text)
            try:
                from transformers import AutoTokenizer
                tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-0.5B-Instruct")
                for h in human[:2]:
                    items.append({"idx": idx, "label": 0, "token_ids": tok.encode(h.read_text())[:250]}); idx += 1
            except Exception:
                pass
            (rd / "heldout.json").write_text(json.dumps(items))
            n += 1
    return n


if __name__ == "__main__":
    shutil.rmtree(RUNS, ignore_errors=True)
    a, d, i = setup_attack(), setup_detect(), setup_implement()
    print("rounds: attack=%d detect=%d implement=%d total=%d" % (a * 3 // 3 * 3, d, i, a + d + i))
