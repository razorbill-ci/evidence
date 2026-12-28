"""Part 4: old against new SciPy, and against what the authors saved. Start: python compare4.py NAME ..."""
import json, sys
from pathlib import Path
from count3 import read
load = lambda d, k: [json.loads(p.read_text(encoding="utf-8")) for p in sorted(d.glob(k + "-[0-9].json"))]
for name in sys.argv[1:]:
    d = Path("results4") / name; runs = {k: load(d, k) for k in ("old", "self", "new", "year", "newest")}
    print("##", name, {k: [r["status"] for r in v] for k, v in runs.items()})
    same = [r for r in runs["old"] + runs["self"]]; R = [read(r, 0) for r in same]; N = [read(r, 0) for r in runs["new"] if r["status"] == "finished"]
    cells = json.loads(Path(d / "saved.ipynb").read_text(encoding="utf-8"))["cells"]
    count = moved = 0
    for c in R[0]:
        steady = all(r[c] == R[0][c] for r in R); count += len(R[0][c][0]) if steady else 0
        if not steady: print("  cell", c, "varies between the old runs"); continue
        if any(n[c] != R[0][c] for n in N):
            agree = all(n[c] == N[0][c] for n in N)
            saved = "\n".join("".join(o.get("text") or o.get("data", {}).get("text/plain") or []) for o in cells[c].get("outputs", []) if o.get("name") != "stderr")
            print(f"  cell {c} CHANGED, new runs agree: {agree}\n    saved by the authors: {saved.strip()[:400]!r}\n    old: {R[0][c][2].strip()[:400]!r}\n    new: {N[0][c][2].strip()[:400]!r}")
            moved += sum(a != b for a, b in zip(R[0][c][0], N[0][c][0]))
    print("  steady numbers", count, "| changed", moved)
    for k in ("year", "newest"):
        good = [read(r, 0) for r in runs[k] if r["status"] == "finished"]
        if not good: print("  ", k, runs[k][0]["status"] if runs[k] else "not run", (runs[k][0]["error"] or "")[-150:] if runs[k] else ""); continue
        for x in good[0]:
            if x in R[0] and all(r[x] == R[0][x] for r in R) and good[0][x] != R[0][x]: print("  ", k, "cell", x, "now", repr(good[0][x][2].strip()[:200]), "all agree:", all(g[x] == good[0][x] for g in good))
    for k in ("old", "new", "year"):
        w = {l.strip()[:160] for r in runs[k] for x in r["cells"] for t in x.get("err", []) for l in t.split("\n") if "arn" in l}; print("  warnings", k, w or "none")
