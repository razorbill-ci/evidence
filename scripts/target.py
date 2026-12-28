"""Part 4 of the rules: only SciPy changes. Start: python target.py NAME [round]. The cases stand in cases4.json."""
import json, subprocess, sys, time
from pathlib import Path
from steps3 import LIMITS, STORE
name, again = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ""
case, vol, out = json.load(open("cases4.json", encoding="utf-8"))[name], f"pilot4-{name}", Path("results4") / (name + again)
out.mkdir(parents=True, exist_ok=True)
print(time.strftime('%H:%M:%S'), 'start')
docker = lambda *a, limit=900: subprocess.run(["docker", *a], capture_output=True, text=True, encoding="utf-8", timeout=limit)
if not (out / "setup.txt").exists():
    docker("volume", "rm", "-f", vol)
    p = docker("run", "--rm", "--name", f"{vol}-setup", *LIMITS, "-v", f"{vol}:/work", *STORE, "pilot3", "bash", "/opt/target.sh", case["repo"], case["commit"], case["folders"], case["day"], case["packages"], "old", "scipy==1.6.3", "new", "scipy==1.7.3", "year", "year:" + str(int(case["day"][:4]) + 1) + case["day"][4:], "newest", "newest")
    (out / "setup.txt").write_text(p.stdout + p.stderr, encoding="utf-8"); print(p.stdout[-1200:], p.stderr[-800:])
    for e in ("old", "new", "year", "newest"): (out / f"{e}.txt").write_text(docker("run", "--rm", "-v", f"{vol}:/work:ro", "pilot3", "cat", f"/work/{e}.txt").stdout, encoding="utf-8")
    a, b = ((out / f"{e}.txt").read_text().split("\n") for e in ("old", "new")); print("differs:", sorted(set(a) ^ set(b)), "| pandas etc.:", [l for l in a if l.startswith(("numpy=", "pandas="))])
# A cut keeps the numbering: dropped cells become empty. Every cut stands in cases4.json
saved = next(p for p in (Path("study-notebooks", case["id"] + ".ipynb"), Path("study-scipy", case["id"] + ".ipynb")) if p.exists())
(out / "saved.ipynb").write_bytes(saved.read_bytes()); book = case["book"]
if "keep" in case or "replace" in case:
    nb = json.loads(saved.read_text(encoding="utf-8"))
    for i, c in enumerate(nb["cells"]):
        if c["cell_type"] == "code":
            c["source"] = "".join(l + "\n" for l in "".join(c["source"]).split("\n") if l.strip() not in case.get("drop_lines", [])) if i in case.get("keep", range(9999)) else ""
            if "replace" in case: c["source"] = c["source"].replace(*case["replace"])
    book = str(Path(case["book"]).parent / "cut.ipynb").replace("\\", "/")
    subprocess.run(["docker", "run", "--rm", "-i", "-v", f"{vol}:/work", "pilot3", "bash", "-c", 'cat > "/work/repo/$1"', "x", book], input=json.dumps(nb), text=True, encoding="utf-8", check=True)
if "mkdir" in case:  # an empty output folder, which Git doesn't store
    subprocess.run(["docker", "run", "--rm", "-v", f"{vol}:/work", "pilot3", "bash", "-c", 'mkdir -p "/work/repo/$1"', "x", case["mkdir"]], check=True)
for env, times, label in (("old", 5, "old"), ("old", 3, "self"), ("new", 3, "new"), ("year", 3, "year"), ("newest", 3, "newest")):
    for i in range(1, times + 1):
        f = out / f"{label}-{i}.json"
        if f.exists(): continue
        p = docker("run", "--rm", "--name", f"{vol}-run", "--network", "none", *LIMITS, "-v", f"{vol}:/work:ro", "pilot3", "bash", "/opt/inside.sh", env, book)
        f.write_text(p.stdout or json.dumps({"status": "no result", "error": p.stderr[-500:], "cells": []}), encoding="utf-8")
        r = json.loads(f.read_text(encoding="utf-8")); print(label, i, r["status"], (r["error"] or "")[-160:], flush=True)
