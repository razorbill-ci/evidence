"""Fetch the source of every Python 3 notebook of the study that imports SciPy. Only reads; nothing is run."""
import csv, sys, urllib.parse, urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
csv.field_size_limit(10**9)
kg, out, have = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
load = lambda n: list(csv.DictReader(open(kg / f"{n}.csv", encoding="utf-8", newline="")))
repos = {r["id"]: r for r in load("repositories")}
mod = {r["notebook_id"]: r["external_any"].split(",") for r in load("notebook_modules")}
books = [b for b in load("notebooks") if b["language_version"].startswith("3") and "scipy" in mod.get(b["id"], ())]
def get(b):
    f = out / f"{b['id']}.ipynb"
    if f.exists() or (have / f.name).exists(): return "there"
    r = repos[b["repository_id"]]
    url = f"https://raw.githubusercontent.com/{r['repository']}/{r['commit']}/{urllib.parse.quote(b['name'])}"
    try: f.write_bytes(urllib.request.urlopen(url, timeout=30).read()); return "fetched"
    except Exception as e: return str(e)[:30]
with ThreadPoolExecutor(16) as p: print(len(books), Counter(p.map(get, books)))
