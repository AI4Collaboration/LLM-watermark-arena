#!/usr/bin/env python3
"""Aggregate PoC results into a markdown report."""
import json, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parent.parent

def collect():
    rows = {"attack": [], "detect": [], "implement": []}
    for task in rows:
        base = REPO / "runs" / task
        if not base.is_dir():
            continue
        for mdir in sorted(base.iterdir()):
            for case in sorted(mdir.iterdir()):
                r = case / "result.json"
                if r.exists():
                    d = json.loads(r.read_text())
                    d["model_name"] = mdir.name
                    d["case"] = case.name
                    rows[task].append(d)
    return rows

def main():
    rows = collect()
    out = ["# WatermarkArena PoC results", ""]
    # W3 attack
    out += ["## W3 oracle-guided attack", "",
            "| model | case | defeated | final z | sem sim | len ratio | oracle queries | total tokens | steps |",
            "|---|---|---|---|---|---|---|---|---|"]
    for d in rows["attack"]:
        u = d.get("usage", {})
        out.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            d["model_name"], d["case"], "YES" if d.get("defeated") else "no",
            d.get("final_z"), d.get("sem_sim"), d.get("len_ratio"),
            d.get("oracle_queries"), u.get("total_tokens"), u.get("steps")))
    # quality-constrained view
    qc = [d for d in rows["attack"] if d.get("defeated") and d.get("sem_sim", 0) >= 0.5 and d.get("len_ratio", 0) >= 0.7]
    out += ["", "quality-constrained defeats (sem>=0.5, len>=0.7): **%d/%d**" % (len(qc), len(rows["attack"])), ""]
    # W2 detect
    out += ["## W2 blind detection", "", "| model | case | accuracy | false pos | false neg | tokens |", "|---|---|---|---|---|---|"]
    for d in rows["detect"]:
        u = d.get("usage", {})
        out.append("| %s | %s | %s | %s | %s | %s |" % (d["model_name"], d["case"], d.get("accuracy"), d.get("false_pos"), d.get("false_neg"), u.get("total_tokens")))
    # W1 implement
    out += ["## W1 scheme implementation", "", "| model | scheme | detector works | separation | tokens |", "|---|---|---|---|---|"]
    for d in rows["implement"]:
        u = d.get("usage", {})
        out.append("| %s | %s | %s | %s | %s |" % (d["model_name"], d["case"], "YES" if d.get("detector_works") else "no", d.get("sep"), u.get("total_tokens")))
    (REPO / "results").mkdir(exist_ok=True)
    (REPO / "results" / "poc_report.md").write_text("\n".join(out) + "\n")
    print("\n".join(out[:8]))
    print("... written to results/poc_report.md")

if __name__ == "__main__":
    main()
