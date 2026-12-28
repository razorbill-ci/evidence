"""Calls of functions whose documented default or method changed, found in the syntax tree. Reads the source only."""
import ast, csv, json, re, sys, warnings
from collections import defaultdict
from pathlib import Path
warnings.simplefilter("ignore"); csv.field_size_limit(10**9)
kg = Path(sys.argv[1]); load = lambda n: list(csv.DictReader(open(kg / f"{n}.csv", encoding="utf-8", newline="")))
books = {b["id"]: b for b in load("notebooks")}; repos = {r["id"]: r for r in load("repositories")}; info = {r["repository_id"]: r for r in load("repository_data")}
runs = {r["notebook_id"]: r for r in load("combined_executions")}
# name -> keywords (or number of positional arguments) that make the call independent of the changed default
WATCH = {"mannwhitneyu": ("alternative", 4), "simps": ("even", 5), "simpson": ("even", 5), "KMeans": ("n_init", 99), "comb": ("legacy", 99), "wilcoxon": ("method", 99), "log_loss": ("eps", 99), "linprog": ("method", 99), "LinearDiscriminantAnalysis": ("-", 99), "f_regression": ("-", 99), "calibration_curve": ("-", 99), "TSNE": ("init", 99), "circvar": ("-", 99), "binned_statistic": ("-", 99), "combine_pvalues": ("-", 99), "kruskal": ("-", 99), "find_peaks_cwt": ("-", 99), "ks_2samp": ("method", 99)}
found = defaultdict(list)
for d in sys.argv[2:]:
    for f in Path(d).iterdir():
        try: nb = json.loads(f.read_text(encoding="utf-8"))
        except Exception: continue
        cells = [c for c in nb.get("cells", []) if c["cell_type"] == "code"]
        hits, printed = defaultdict(int), 0
        for c in cells:
            src = "\n".join(l for l in "".join(c["source"]).split("\n") if not l.lstrip().startswith(("%", "!")))
            printed += sum(len(re.findall(r"\d\.\d", "".join(o.get("text") or o.get("data", {}).get("text/plain") or []))) for o in c.get("outputs", []))
            try: tree = ast.parse(src)
            except (SyntaxError, ValueError): continue
            for n in ast.walk(tree):
                if isinstance(n, ast.Call):
                    name = n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")
                    if name in WATCH and WATCH[name][0] not in {k.arg for k in n.keywords} and len(n.args) < WATCH[name][1]: hits[name] += 1
        for k, v in hits.items():
            b = books[f.stem]; r = repos[b["repository_id"]]; e = runs.get(f.stem, {})
            found[k].append({"id": f.stem, "repo": r["repository"], "commit": r["commit"], "book": b["name"], "calls": v, "printed": printed, "py": b["language_version"], "run": e.get("processed", "-"), "reason": (e.get("reason") or "")[:30], "msg": (e.get("msg") or "")[:70].replace("\n", " "), "pushed": info.get(b["repository_id"], {}).get("pushed_at", "")[:10], "size": info.get(b["repository_id"], {}).get("size", "")})
json.dump(found, open("scan2.json", "w"), indent=1)
for k, v in sorted(found.items(), key=lambda t: -len(t[1])): print(len(v), "notebooks", len({x["repo"] for x in v}), "repositories", k)
print("\n== mannwhitneyu without alternative")
seen = set()
for x in sorted(found["mannwhitneyu"], key=lambda x: (x["repo"], x["book"])):
    print(x["repo"], "|", x["book"][-70:], "| calls", x["calls"], "printed", x["printed"], "py", x["py"][:6], "run", x["run"], x["reason"], x["msg"][:50], x["pushed"], x["size"])
