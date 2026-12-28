"""Set up and run the chosen notebooks one after another. Start: python drive.py 5 6 7"""
import json, subprocess, sys, time
from pathlib import Path
PACKAGES = {1: ". pandas matplotlib", 2: ". scanpy matplotlib", 3: ". matplotlib", 4: "pandas matplotlib", 5: "matplotlib", 6: "matplotlib scipy seaborn",
            7: "pandas openpyxl", 8: ". pandas matplotlib", 9: ". matplotlib", 10: "pandas scipy scikit-learn"}
WARM = {2, 8}
PLAN = [("old", 5, "old"), ("old", 3, "self"), ("numpy2", 3, "numpy2"), ("numpy1", 3, "numpy1"), ("all", 3, "all")]
LIMITS = ["--cpus", "2", "--memory", "4g", "--memory-swap", "4g", "--pids-limit", "512", "--cap-drop", "ALL", "--security-opt", "no-new-privileges"]
choice = {r["number"]: r for r in json.load(open("choice.json", encoding="utf-8")) if not r["left_out"]}
stop_at = time.mktime((2026, 12, 28, 16, 0, 0, 0, 0, -1))

def docker(*args, limit):
    try:
        p = subprocess.run(["docker", *args], capture_output=True, text=True, encoding="utf-8", timeout=limit)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return -1, "", "over the time limit"

def say(*words):
    line = time.strftime("%H:%M:%S ") + " ".join(map(str, words))
    print(line, flush=True)
    open("drive.log", "a", encoding="utf-8").write(line + "\n")

for n in map(int, sys.argv[1:]):
    r, vol, out = choice[n], f"pilot-{n:02}", Path("results") / f"{n:02}"
    out.mkdir(parents=True, exist_ok=True)
    if not (out / "setup.txt").exists():
        docker("volume", "rm", "-f", vol, limit=60)
        code, text, err = docker("run", "--rm", "--name", f"{vol}-setup", *LIMITS, "-v", f"{vol}:/work", "pilot", "bash", "/opt/setup.sh", r["repository"], r["commit"], r["date"], PACKAGES[n], limit=2400)
        (out / "setup.txt").write_text(text + err, encoding="utf-8")
        say(n, "set-up", code, (text + err).strip()[-900:])
        for name in ("old", "numpy2", "numpy1", "all"):
            (out / f"{name}.txt").write_text(docker("run", "--rm", "-v", f"{vol}:/work:ro", "pilot", "cat", f"/work/{name}.txt", limit=60)[1], encoding="utf-8")
    if "FAILED fetch" in (out / "setup.txt").read_text(encoding="utf-8") or "FAILED install" in (out / "setup.txt").read_text(encoding="utf-8"):
        continue
    if n in WARM and not (out / "warm.json").exists():
        code, text, err = docker("run", "--rm", "--name", f"{vol}-warm", *LIMITS, "-v", f"{vol}:/work", "pilot", "bash", "/opt/inside.sh", "old", r["notebook"], "warm", limit=1000)
        (out / "warm.json").write_text(text, encoding="utf-8"); say(n, "warm-up", code, text[:300], err[-300:])
    for env, times, label in PLAN:
        for i in range(1, times + 1):
            target = out / f"{label}-{i}.json"
            if target.exists():
                continue
            if time.time() > stop_at:
                say("stopped at the agreed time"); sys.exit()
            t = time.time()
            code, text, err = docker("run", "--rm", "--name", f"{vol}-run", "--network", "none", *LIMITS, "-v", f"{vol}:/work:ro", "pilot", "bash", "/opt/inside.sh", env, r["notebook"], limit=1000)
            try: res = json.loads(text)
            except ValueError: res = {"status": "no result", "error": f"exit {code}: {(text + err)[-800:]}", "cells": []}
            res["seconds"] = round(time.time() - t, 1)
            target.write_text(json.dumps(res), encoding="utf-8")
            say(n, label, i, res["status"], (res["error"] or "")[:200].replace("\n", " "), res["seconds"], "s")
        if label == "old" and all(json.loads((out / f"old-{i}.json").read_text(encoding="utf-8"))["status"] != "finished" for i in range(1, 6)):
            say(n, "the old version doesn't run, so nothing to compare"); break
say("done", *sys.argv[1:])
