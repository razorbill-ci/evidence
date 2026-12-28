"""Part 5: which of the notebooks that call KMeans without n_init have a fixed seed and their data? Reads the source only."""
import ast,json,re,subprocess,sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8"); trees={}
for x in json.load(open("scan2.json"))["KMeans"]:
    p=Path("study-notebooks",x["id"]+".ipynb"); p=p if p.exists() else Path("study-scipy",x["id"]+".ipynb"); nb=json.loads(p.read_text(encoding="utf-8"))
    seeded=total=0; glob=False; first=None
    for i,c in enumerate(nb["cells"]):
        if c["cell_type"]!="code": continue
        src="\n".join(l for l in "".join(c["source"]).split("\n") if not l.lstrip().startswith(("%","!")))
        if re.search(r"(?:np|numpy)\.random\.seed\(|(?<!\w)random\.seed\(",src): glob=True
        try: t=ast.parse(src)
        except SyntaxError: continue
        for n in ast.walk(t):
            if isinstance(n,ast.Call) and (n.func.attr if isinstance(n.func,ast.Attribute) else getattr(n.func,"id",""))=="KMeans":
                k={a.arg for a in n.keywords}
                if "n_init" in k: continue
                total+=1; first=i if first is None else first; last=i
                seeded+= "random_state" in k and not any(a.arg=="random_state" and isinstance(a.value,ast.Constant) and a.value.value is None for a in n.keywords)
                minib="init" in k
    code="\n".join("".join(c["source"]) for c in nb["cells"][:last+1] if c["cell_type"]=="code")
    if x["repo"] not in trees:
        q=subprocess.run(["gh","api",f"repos/{x['repo']}/git/trees/{x['commit']}?recursive=1"],capture_output=True,text=True,encoding="utf-8"); d=subprocess.run(["gh","api",f"repos/{x['repo']}/commits/{x['commit']}","--jq",".commit.committer.date"],capture_output=True,text=True).stdout.strip()[:10]
        t=json.loads(q.stdout)["tree"] if q.returncode==0 else None; trees[x["repo"]]=(t and {e["path"].split("/")[-1]:e.get("size",0) for e in t if e["type"]=="blob"},d)
    t,d=trees[x["repo"]]
    f=sorted({re.split(r"[/\\]",a)[-1] for a in re.findall(r'''["']([^"'\n]+\.(?:csv|tsv|txt|xlsx?|pkl|pickle|npy|npz|h5|json|mat|gz|zip|h5ad|parquet|feather|joblib))["']''',code)})
    print(f"{x['id']} {x['repo']} | {x['book'][-48:]} | {d} | KMeans {total} seeded {seeded} global {glob} | cell {first}/{len(nb['cells'])} | printed {x['printed']} run {x['run']} {x['reason'][:20]} | files {sum(a in t for a in f) if t else 'GONE'}/{len(f)} missing {[a[:40] for a in f if t and a not in t][:4]}")
