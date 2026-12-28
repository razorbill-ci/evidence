"""Part 5: old against new scikit-learn, and the check of the cause. Start: python compare5.py NAME ..."""
import json, sys
from pathlib import Path
from count3 import read
sys.stdout.reconfigure(encoding="utf-8")
for name in sys.argv[1:]:
    d = Path("results5") / name; L = lambda k: [json.loads(p.read_text(encoding="utf-8")) for p in sorted(d.glob(k + "-[0-9].json"))]
    R = {k: L(k) for k in ("old", "self", "new", "back", "auto")}; print("##", name, {k: [r["status"] for r in v] for k, v in R.items()})
    ok = {k: [read(r, 0) for r in v if r["status"] == "finished"] for k, v in R.items()}; O = ok["old"] + ok["self"]; cells = json.loads((d / "saved.ipynb").read_text(encoding="utf-8"))["cells"]
    if not O or not ok["new"]: continue
    clean = lambda t: " ".join(t.split()); n = 0
    for c in O[0]:
        if len({clean(r[c][2]) for r in O}) > 1: print("  cell", c, "varies in the old version"); continue
        n += len(O[0][c][0]); a = clean(O[0][c][2]); b = {clean(r[c][2]) for r in ok["new"]}
        if b == {a}: continue
        same = lambda k, t: all(clean(r[c][2]) == t for r in ok[k]) and len(ok[k])
        sv = clean("\n".join("".join(o.get("text") or o.get("data", {}).get("text/plain") or []) for o in cells[c].get("outputs", []) if o.get("name") != "stderr"))
        print(f"  cell {c} CHANGED; new runs agree {len(b) == 1}; n_init=10 brings the old back: {same('back', a)}; auto in the old gives the new: {same('auto', sorted(b)[0])}")
        print("     saved:", sv[:420]); print("     old:  ", a[:420]); print("     new:  ", sorted(b)[0][:420])
    print("  numbers compared:", n)
    for k in ("old", "new"): print("  warnings", k, sorted({l.strip()[-170:] for r in R[k] for x in r["cells"] for t in x.get("err", []) for l in t.split("\n") if "Warning" in l})[:4])
