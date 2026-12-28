import json,re,subprocess,sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
F=json.load(open('scan2.json'))["mannwhitneyu"]; trees={}
for x in F:
    if x["repo"] not in trees:
        p=subprocess.run(["gh","api",f"repos/{x['repo']}/git/trees/{x['commit']}?recursive=1"],capture_output=True,text=True,encoding="utf-8"); trees[x["repo"]]={e["path"].split("/")[-1] for e in json.loads(p.stdout or '{"tree":[]}')["tree"]} if p.returncode==0 else None
    t=trees[x["repo"]]
    p=Path("study-notebooks",x["id"]+".ipynb"); p=p if p.exists() else Path("study-scipy",x["id"]+".ipynb")
    nb=json.loads(p.read_text(encoding="utf-8")); code=["".join(c["source"]) for c in nb["cells"] if c["cell_type"]=="code"]
    last=max(i for i,c in enumerate(code) if "mannwhitneyu(" in c); src="\n".join(code[:last+1])
    files=sorted({re.split(r"[/\\]",f)[-1] for f in re.findall(r'''["']([^"'\n]+\.(?:csv|tsv|txt|xlsx?|pkl|npy|npz|h5|json|mat|gz|zip|h5ad))["']''',src)})
    print(x["repo"],"|",x["book"][-50:],"| repo gone" if t is None else f"| {sum(f in t for f in files)} of {len(files)} files there; missing {[f for f in files if f not in t][:6]}")
