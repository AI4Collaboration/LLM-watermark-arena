#!/usr/bin/env python3
"""Run the PoC matrix with a worker pool. skip-if-valid: rounds with result.json are skipped."""
import json, pathlib, subprocess, sys, threading, queue, time
REPO = pathlib.Path(__file__).resolve().parent.parent
MODELS = {"deepseek": "deepseek/deepseek-v4.1-flash-1017", "kimi": "moonshotai/kimi-k3.1-pro", "glm": "z-ai/glm-5.3"}

def rounds():
    out = []
    for task in ("attack", "detect", "implement", "generate"):
        base = REPO / "runs" / task
        if not base.is_dir():
            continue
        for mdir in sorted(base.iterdir()):
            for case in sorted(mdir.iterdir()):
                if case.is_dir() and not (case / "result.json").exists():
                    out.append((task, MODELS[mdir.name], case))
    return out

def worker(q, wid):
    while True:
        try:
            task, model, case = q.get_nowait()
        except queue.Empty:
            return
        log = case / "run.log"
        with log.open("w") as lf:
            subprocess.run(["uv", "run", "--quiet", "--with", "transformers",
                            "python3", str(REPO / "tools" / "wm_round.py"),
                            "--task", task, "--model", model, "--rundir", str(case),
                            "--seconds", "1500", "--steps", "40"],
                           stdout=lf, stderr=subprocess.STDOUT, cwd=str(REPO), timeout=2400)
        print("[w%d] done %s/%s" % (wid, task, case.name), flush=True)

if __name__ == "__main__":
    rs = rounds()
    print("todo:", len(rs))
    q = queue.Queue()
    for r in rs:
        q.put(r)
    nw = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    ts = [threading.Thread(target=worker, args=(q, i), daemon=True) for i in range(nw)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    print("all done")
