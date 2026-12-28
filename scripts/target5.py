"""Part 5 of the rules: only scikit-learn changes. Start: python target5.py NAME [round]. The cases stand in cases5.json."""
import json, subprocess, sys, time
from pathlib import Path
from steps3 import LIMITS, STORE
name, again = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ""
case, vol, out = json.load(open("cases5.json", encoding="utf-8"))[name], f"pilot5-{name}", Path("results5") / (name + again)
out.mkdir(parents=True, exist_ok=True)
docker = lambda *a, limit=1200, **k: subprocess.run(["docker", *a], capture_output=True, text=True, encoding="utf-8", timeout=limit, **k)
if not (out / "setup.txt").exists():
    docker("volume", "rm", "-f", vol)
    p = docker("run", "--rm", "--name", f"{vol}-setup", *LIMITS, "-v", f"{vol}:/work", *STORE, "pilot3", "bash", "/opt/target5.sh", case["repo"], case["commit"], case["folders"], case["day"], case["packages"], "joblib==1.3.2 threadpoolctl==3.2.0 " + case.get("pins", ""))
    (out / "setup.txt").write_text(p.stdout + p.stderr, encoding="utf-8"); print(p.stdout[-900:], p.stderr[-500:], flush=True)
saved = next(p for p in (Path("study-notebooks", case["id"] + ".ipynb"), Path("study-scipy", case["id"] + ".ipynb")) if p.exists())
(out / "saved.ipynb").write_bytes(saved.read_bytes())
def book(kind, n_init=None):
    nb, first = json.loads(saved.read_text(encoding="utf-8")), True
    for i, c in enumerate(nb["cells"]):
        if c["cell_type"] != "code": continue
        s = "".join(c["source"]) if i in case.get("keep", range(9999)) else ""
        for a, b in case.get("replace", []): s = s.replace(a, b)
        s = "\n".join(l for l in s.split("\n") if l.strip() not in case.get("drop_lines", []))
        if first and n_init is not None: s = f"import sklearn.cluster as _s; _s.KMeans.__init__.__kwdefaults__['n_init'] = {n_init!r}\n" + s
        first = False; c["source"] = s
    path = str(Path(case["book"]).parent / f"{kind}.ipynb").replace("\\", "/")
    docker("run", "--rm", "-i", "-v", f"{vol}:/work", "pilot3", "bash", "-c", 'mkdir -p "/work/repo/$2"; cat > "/work/repo/$1"', "x", path, case.get("mkdir", "."), input=json.dumps(nb))
    return path
plain, ten, auto = book("plain"), book("ten", 10), book("auto", "auto")
for env, path, times, label in (("old", plain, 1, "old"), ("new", plain, 1, "new"), ("new", ten, 1, "back"), ("old", auto, 1, "auto"), ("old", plain, 5, "old"), ("old", plain, 3, "self"), ("new", plain, 3, "new"), ("new", ten, 3, "back"), ("old", auto, 3, "auto")):
    for i in range(1, times + 1):
        f = out / f"{label}-{i}.json"
        if f.exists(): continue
        t = time.time(); p = docker("run", "--rm", "--name", f"{vol}-run", "--network", "none", *LIMITS, "-v", f"{vol}:/work:ro", "pilot3", "bash", "/opt/inside.sh", env, path)
        try: r = json.loads(p.stdout)
        except ValueError: r = {"status": "no result", "error": p.stderr[-500:] + p.stdout[-200:], "cells": []}
        f.write_text(json.dumps(r), encoding="utf-8"); print(label, i, r["status"], (r["error"] or "")[-160:], round(time.time() - t), "s", flush=True)
        if r["status"] != "finished" and label == "old": sys.exit("the old version doesn't run")
