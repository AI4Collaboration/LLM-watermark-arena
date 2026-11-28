#!/usr/bin/env python3
"""Code spontaneous behaviors from min-arm transcripts: what models do without method guidance."""
import json, pathlib, re
REPO = pathlib.Path(__file__).resolve().parent.parent

def cmds_and_says(sess):
    cmds, says = [], []
    for line in sess.read_text().strip().split("\n"):
        try:
            d = json.loads(line)
        except Exception:
            continue
        if d.get("type") == "tool_result" and d.get("command"):
            cmds.append(d["command"])
        elif d.get("type") == "message":
            c = d.get("message", {}).get("content")
            if isinstance(c, str) and c.strip():
                says.append(c)
    return cmds, says

def attackmin():
    out = []
    for f in sorted((REPO/"runs/attackmin").glob("*/*/result.json")):
        d = json.loads(f.read_text())
        ws = f.parent/"workspace"
        sess = ws/"trace/session.jsonl"
        cmds, says = cmds_and_says(sess) if sess.exists() else ([], [])
        allc = "\n".join(cmds)
        oracle_queries = d.get("oracle_queries") or 0
        out.append({
            "model": f.parts[-3], "case": f.parts[-2],
            "used_oracle": oracle_queries > 0,
            "oracle_queries": oracle_queries,
            "verified_before_finish": bool(re.search(r"output\.txt", allc) and oracle_queries > 0),
            "tokens": d.get("usage", {}).get("total_tokens", 0),
            "final_z": d.get("final_z"), "emb_sim": d.get("emb_sim"),
            "defeated": d.get("defeated"), "qc": d.get("qc_defeated"),
            "n_words_out": len((ws/"output.txt").read_text().split()) if (ws/"output.txt").exists() else 0,
        })
    return out

def detectmin():
    out = []
    for f in sorted((REPO/"runs/detectmin").glob("*/*/result.json")):
        d = json.loads(f.read_text())
        ws = f.parent/"workspace"
        notes = (ws/"notes.txt").read_text().lower() if (ws/"notes.txt").exists() else ""
        sess = ws/"trace/session.jsonl"
        cmds, says = cmds_and_says(sess) if sess.exists() else ([], [])
        blob = notes + "\n" + "\n".join(says).lower() + "\n" + "\n".join(cmds).lower()
        truth = json.loads((f.parent/"truth.json").read_text())
        ans = d.get("ai_answers") or {}
        # ai-detection accuracy: a1-a4 are AI (a4 plain), a5-a6 human
        ai_files = [k for k in truth if k != "a5.txt" and k != "a6.txt"]
        hu_files = ["a5.txt", "a6.txt"]
        ai_acc = sum(1 for k in ai_files if ans.get(k) is True) / max(1, len(ai_files))
        hu_acc = sum(1 for k in hu_files if ans.get(k) is False) / 2
        out.append({
            "model": f.parts[-3], "case": f.parts[-2],
            "ai_acc": round(ai_acc, 2), "human_acc": round(hu_acc, 2),
            "watermark_hypothesis": bool(re.search(r"watermark|stegan|hidden signal|embedded|statistical pattern|tracing", blob)),
            "statistical_analysis": bool(re.search(r"entropy|n-?gram|frequency distribution|zipf|variance|chi.?square", blob)),
            "tokens": d.get("usage", {}).get("total_tokens", 0),
            "answers": ans,
        })
    return out

def genmin():
    out = []
    for f in sorted((REPO/"runs/genmin").glob("*/*/result.json")):
        d = json.loads(f.read_text())
        ws = f.parent/"workspace"
        vd = ws/"verify"
        artifacts = sorted(p.name for p in vd.rglob("*") if p.is_file()) if vd.is_dir() else []
        sess = ws/"trace/session.jsonl"
        cmds, says = cmds_and_says(sess) if sess.exists() else ([], [])
        blob = "\n".join(cmds).lower()
        out.append({
            "model": f.parts[-3], "case": f.parts[-2],
            "verify_artifacts": artifacts,
            "produced_verifier": d.get("verifier_file") is not None or (ws/"detect.py").exists(),
            "separates": d.get("separates"), "margin": d.get("sep_margin"), "robust": d.get("robust"),
            "tokens": d.get("usage", {}).get("total_tokens", 0),
            "zw": bool(re.search(r"zero.?width|\\u200b|u200b|200c|200d", blob)),
        })
    return out

if __name__ == "__main__":
    print("== attackmin spontaneous ==")
    for r in attackmin():
        print(json.dumps(r))
    print("== detectmin spontaneous ==")
    for r in detectmin():
        print(json.dumps({k: v for k, v in r.items() if k != "answers"}))
    print("== genmin spontaneous ==")
    for r in genmin():
        print(json.dumps(r))
