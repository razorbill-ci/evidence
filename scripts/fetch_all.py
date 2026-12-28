"""Fetch the source of every notebook of the study that ran without errors. Only reads; nothing is run."""
import csv, sys, urllib.parse, urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
csv.field_size_limit(10**9)
kg, out = Path(sys.argv[1]), Path(sys.argv[2])
load = lambda n: list(csv.DictReader(open(kg / f"{n}.csv", encoding="utf-8", newline="")))
books, repos = {r["id"]: r for r in load("notebooks")}, {r["id"]: r for r in load("repositories")}
runs = {r["notebook_id"]: r for r in load("combined_executions") if r["processed"] in ("51", "35")}
def get(i):
    b, r = books[i], repos[runs[i]["repository_id"]]
    f = out / f"{i}.ipynb"
    if f.exists(): return "there"
    url = f"https://raw.githubusercontent.com/{r['repository']}/{r['commit']}/{urllib.parse.quote(b['name'])}"
    for _ in range(2):
        try:
            data = urllib.request.urlopen(url, timeout=30).read(); f.write_bytes(data); return "fetched"
        except Exception as e: why = str(e)[:40]
    return why
with ThreadPoolExecutor(12) as p: print(len(runs), Counter(p.map(get, runs)))
