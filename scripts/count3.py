"""The count of part 3 by the rules in the rules. Run in this folder: python count3.py [number ...]"""
import json, re, sys
from pathlib import Path
from compare import ADDRESS, NUMBER, WRAPPED_BOOL, WRAPPER
LOGS = {30}  # prints its results as a log
NOT_RESULTS = re.compile(r"<Figure size|<Axes|<AxesSubplot|^Text\(|pyLabFEA version|it/s\]|B/s\]")
STAMP = re.compile(r"^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d ")
STEPS = ["step-6", "step-12", "step-18", "step-24", "step-36", "step-newest"]

def read(run, n):
    out = {}
    for c in run["cells"]:
        text = "\n".join(c["text"] + (c.get("err", []) if n in LOGS else []))
        text = "\n".join(STAMP.sub("", l) for l in text.split("\n") if not NOT_RESULTS.search(l))
        text = WRAPPED_BOOL.sub(r"\1", WRAPPER.sub(r"\1", ADDRESS.sub("ADDR", text)))
        out[c["cell"]] = ([float(x) for x in NUMBER.findall(text)], " ".join(NUMBER.sub("#", text).split()), text)
    return out

def steps(d, n):
    load = lambda k: [json.loads(p.read_text(encoding="utf-8")) for p in sorted(d.glob(k + "-[0-9].json"))]
    old = load("old") + load("self")
    if len(old) < 8 or {r["status"] for r in old} != {"finished"}:
        return None, []
    old = [read(r, n) for r in old]
    steady = {}  # cell -> positions that are the same in all 8 runs
    varies = 0
    for c in old[0]:
        if len({(r[c][1], len(r[c][0])) for r in old}) > 1:
            varies += len(old[0][c][0]); continue
        steady[c] = [i for i, vals in enumerate(zip(*(r[c][0] for r in old))) if len(set(map(str, vals))) == 1]
        varies += len(old[0][c][0]) - len(steady[c])
    base = {"numbers": sum(map(len, steady.values())), "varies": varies}
    found = []
    for s in STEPS:
        new = load(s)
        if len(new) < 3: continue
        if {r["status"] for r in new} != {"finished"}:
            found.append({"step": s, "status": new[0]["status"], "error": (new[0]["error"] or "")[-160:]}); continue
        new = [read(r, n) for r in new]
        moved, tiny, form, split = [], [], [], []
        for c, places in steady.items():
            if not places: continue
            if any((r[c][1], len(r[c][0])) != (old[0][c][1], len(old[0][c][0])) for r in new):
                form.append(c); continue
            for i in places:
                a, b = old[0][c][0][i], [r[c][0][i] for r in new]
                if all(str(x) == str(a) for x in b): continue
                if len(set(map(str, b))) > 1: split.append((c, i, a, b)); continue
                size = abs(a - b[0]) / max(abs(a), abs(b[0])) if a == a and b[0] == b[0] else float("inf")
                (tiny if size < 1e-6 else moved).append((c, i, a, b[0], size))
        found.append({"step": s, "status": "finished", "moved": moved, "tiny": tiny, "form": form, "split": split})
    return base, found

if __name__ == "__main__":
    want = set(map(int, sys.argv[1:]))
    for d in sorted(Path("results3").iterdir()):
        n = int(d.name)
        if want and n not in want: continue
        base, found = steps(d, n)
        done = (d / "done.txt").read_text(encoding="utf-8")[:230].replace("\n", " ") if (d / "done.txt").exists() else "still running"
        print(f"## {n:02} {base or 'no old version to compare with'} | {done}")
        for f in found:
            if f["status"] != "finished": print("  ", f["step"], f["status"], f["error"][-120:]); continue
            print("  ", f["step"], "moved", len(f["moved"]), "last digits", len(f["tiny"]), "form", f["form"], "new runs differ", len(f["split"]))
            for m in f["moved"][:3]: print("       cell %d, number %d: %r -> %r (%.2g)" % m)
