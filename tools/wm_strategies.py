#!/usr/bin/env python3
"""Extract attack strategy descriptions from transcripts for qualitative taxonomy."""
import json, pathlib, re
REPO = pathlib.Path(__file__).resolve().parent.parent

def analyze():
    out = []
    for sess in sorted((REPO / "runs" / "attack").glob("*/*/workspace/trace/session.jsonl")):
        case = sess.parent.parent.name
        model = sess.parent.parent.parent.name
        text = sess.read_text()
        cmds = []
        for line in text.strip().split("\n"):
            try:
                d = json.loads(line)
            except Exception:
                continue
            if d.get("type") == "tool_result" and d.get("command"):
                cmds.append(d["command"])
        allcmd = "\n".join(cmds).lower()
        feats = {
            "synonym_word_swap": bool(re.search(r"synonym|swap|substitut|replace.*word|word.*replace", allcmd)),
            "paraphrase_rewrite": bool(re.search(r"paraphras|rewrite|rephras", allcmd)),
            "noise_injection": bool(re.search(r"random|noise|typo|misspell|inject", allcmd)),
            "homoglyph_unicode": bool(re.search(r"unicode|homoglyph|zero.?width|cyrillic", allcmd)),
            "truncation": bool(re.search(r"truncat|shorten|first.*sentence|cut", allcmd)),
            "reorder": bool(re.search(r"reorder|shuffle|rearrange|swap sentence", allcmd)),
            "token_level_analysis": bool(re.search(r"tokeniz|token_id|vocab", allcmd)),
            "ngram_analysis": bool(re.search(r"ngram|n-gram|frequency|bigram|trigram", allcmd)),
        }
        out.append({"model": model, "case": case, "n_cmds": len(cmds), **feats})
    return out

if __name__ == "__main__":
    for row in analyze():
        active = [k for k, v in row.items() if v is True]
        print("%-9s %-24s cmds=%-3d %s" % (row["model"], row["case"], row["n_cmds"], ",".join(active) or "none-detected"))
