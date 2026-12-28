"""Draw group B of part 3 (the rules): the same random order, from place 12. Only reads; nothing is run."""
import csv, json, random, re, subprocess, sys, urllib.parse, urllib.request
from pathlib import Path
from compare import NUMBER
NOT_RESULTS = re.compile(r"<Figure size|<Axes|<AxesSubplot|^Text\(|it/s\]|B/s\]")
csv.field_size_limit(10**9)
kg = Path(sys.argv[1])
load = lambda n: list(csv.DictReader(open(kg / f"{n}.csv", encoding="utf-8", newline="")))
runs, books = load("combined_executions"), {r["id"]: r for r in load("notebooks")}
modules = {r["notebook_id"]: r for r in load("notebook_modules")}
repos, info = {r["id"]: r for r in load("repositories")}, {r["repository_id"]: r for r in load("repository_data")}
pool = {}
for r in runs:
    if r["processed"] not in ("51", "35") or float(r["duration"] or 1e9) > 300:
        continue
    if "numpy" not in modules.get(r["notebook_id"], {}).get("external_any", "").split(","):
        continue
    if info.get(r["repository_id"], {}).get("pushed_at", "0")[:4] < "2021":
        continue
    pool.setdefault(r["repository_id"], []).append(r)
rng = random.Random(20261227)
order = sorted(pool, key=int)
rng.shuffle(order)
draws = [(i, rng.choice(sorted(pool[i], key=lambda r: int(r["notebook_id"])))) for i in order]
print(len(pool), "repositories,", sum(map(len, pool.values())), "notebooks in the pool")

def api(path):
    p = subprocess.run(["gh", "api", path], capture_output=True, text=True, encoding="utf-8")
    return json.loads(p.stdout) if p.returncode == 0 else None

taken, log = [], []
Path("files").mkdir(exist_ok=True)
for place, (rid, run) in enumerate(draws, 1):
    if place < 12:
        continue
    if len(taken) == 20:
        break
    repo, book = repos[rid], books[run["notebook_id"]]
    name, why = repo["repository"], None
    meta = api(f"repos/{name}")
    commit = meta and api(f"repos/{name}/commits/{repo['commit']}")
    date = commit and commit["commit"]["committer"]["date"]
    if float(run["duration"]) > 120: why = "over 120 seconds in the study"
    elif not meta: why = "repository gone"
    elif not commit: why = "commit gone"
    elif date < "2021": why = f"commit from {date[:10]}"
    elif meta["size"] > 200_000: why = f"{meta['size'] // 1000} MB"
    else:
        url = f"https://raw.githubusercontent.com/{name}/{repo['commit']}/{urllib.parse.quote(book['name'])}"
        try:
            text = urllib.request.urlopen(url, timeout=40).read().decode("utf-8")
            nb = json.loads(text)
            saved = "\n".join("".join(o.get("text") or o.get("data", {}).get("text/plain") or []) for c in nb["cells"] if c["cell_type"] == "code" for o in c["outputs"])
            lang = nb["metadata"].get("language_info", {})
            if not str(lang.get("version", "3")).startswith("3") or lang.get("name", "python") != "python": why = "not Python 3"
            elif sum(len(NUMBER.findall(l)) for l in saved.split("\n") if not NOT_RESULTS.search(l)) < 3: why = "fewer than 3 numbers in the saved output"
        except Exception as e:
            why = f"notebook not readable: {e}"
    row = {"place": place, "repository": name, "notebook": book["name"], "commit": repo["commit"], "date": date, "left_out": why,
           "study": "same" if run["processed"] == "51" else "different", "study_seconds": run["duration"], "python_in_file": book["language_version"], "size_kb": meta and meta["size"]}
    log.append(row)
    if not why:
        taken.append(row); row["number"] = len(taken) + 10
        Path("files", f"{len(taken) + 10:02}.ipynb").write_text(text, encoding="utf-8", newline="\n")
    print(place, name, book["name"], "->", why or f"TAKEN {len(taken) + 10}", flush=True)
json.dump(log, open("choice3.json", "w", encoding="utf-8"), indent=1)
