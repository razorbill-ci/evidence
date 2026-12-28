"""The final count: like count.py, but without the lines that are not results. Run in this folder."""
import json, re
from pathlib import Path
from compare import compare, read
NOT_RESULTS = re.compile(r"<Figure size|<Axes|<AxesSubplot|^Text\(|pyLabFEA version|Retrying \(Retry|it/s\]|B/s\]")
taken_out = {}
def load(d, k):
    runs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(d.glob(k + "-*.json"))]
    for r in runs:
        for c in r["cells"]:
            lines = "\n".join(c["text"]).split("\n")
            for l in lines:
                if NOT_RESULTS.search(l): taken_out.setdefault(d.name, set()).add((c["cell"], l[:70]))
            c["text"] = ["\n".join(l for l in lines if not NOT_RESULTS.search(l))]
    return runs
for d in sorted(Path("results").iterdir()):
    old = load(d, "old")
    if not old or {r["status"] for r in old} != {"finished"}: print(d.name, "old version:", old[0]["status"] if old else "not installed"); continue
    for k in ("self", "numpy2", "numpy1", "all"):
        new = load(d, k)
        if {r["status"] for r in new} != {"finished"}: print(d.name, k, [r["status"] for r in new], new[0]["error"].strip().split("\n")[-1][:110]); continue
        c = compare(old, new); same = len({json.dumps(sorted((str(a), b) for a, b in read(r)[0].items())) for r in old + new}) == 1
        print(d.name, k, "compared", c["compared"], "varies", c["varies_in_old_version"], "moved", [(m["cell"], round(m["relative"], 4)) for m in c["moved"]], "form", c["changed_form"], "unsteady", c["unsteady_form"], "every digit the same in all runs:", same)
print("\nTaken out by hand:")
for n, s in taken_out.items(): print(n, len(s), sorted(s, key=str)[:9])
