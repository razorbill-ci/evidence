"""Every package half a year newer than the old version, for the cases of part 4. Start: python half.py NAME ROUND ..."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from count3 import read
from steps3 import LIMITS, STORE
cases = json.load(open("cases4.json", encoding="utf-8"))
def one(a):
    name, rnd = a; c, vol, out = cases[name], f"pilot4-{name}", Path("results4") / (name + rnd)
    y, m, d = map(int, c["day"].split("-")); m += 6; day = f"{y + (m > 12)}-{(m - 1) % 12 + 1:02}-{min(d, 28):02}"
    f = lambda *x: subprocess.run(["docker", "run", "--rm", *LIMITS, *x], capture_output=True, text=True, encoding="utf-8")
    s = f("-v", f"{vol}:/work", *STORE, "pilot3", "bash", "/opt/step.sh", "half", day, c["packages"] + " scipy"); (out / "half.txt").write_text(s.stdout + s.stderr)
    book = str(Path(c["book"]).parent / "cut.ipynb").replace("\\", "/") if "keep" in c else c["book"]
    for i in (1, 2, 3):
        (out / f"half-{i}.json").write_text(f("--network", "none", "-v", f"{vol}:/work:ro", "pilot3", "bash", "/opt/inside.sh", "half", book).stdout, encoding="utf-8")
    R = [json.loads((out / f"half-{i}.json").read_text(encoding="utf-8")) for i in (1, 2, 3)]; N = json.loads((out / "new-1.json").read_text(encoding="utf-8")); O = json.loads((out / "old-1.json").read_text(encoding="utf-8"))
    tests = [k for k in read(O, 0) if read(O, 0)[k] != read(N, 0)[k]]
    return name, day, [l for l in s.stdout.split("\n") if l.startswith(("numpy=", "pandas=", "scipy="))], [r["status"] for r in R], (R[0]["error"] or "")[-150:], {k: all(read(r, 0).get(k) == read(N, 0)[k] for r in R) for k in tests}
with ThreadPoolExecutor(2) as p:
    for r in p.map(one, zip(sys.argv[1::2], sys.argv[2::2])): print(*r, sep=" | ", flush=True)
