import json,re,sys,csv
from pathlib import Path
from compare import NUMBER
csv.field_size_limit(10**9)
kg=Path(sys.argv[1]); C=[r for r in json.load(open('choice.json',encoding='utf-8')) if not r['left_out']]
rp={r['repository']:r for r in csv.DictReader(open(kg/'repositories.csv',encoding='utf-8',newline=''))}
rf={}
for r in csv.DictReader(open(kg/'requirement_files.csv',encoding='utf-8',newline='')): rf.setdefault(r['repository_id'],[]).append(r)
for r in C:
    nb=json.load(open(f"files/{r['number']:02}.ipynb",encoding='utf-8')); src='\n'.join(''.join(c['source']) for c in nb['cells'] if c['cell_type']=='code')
    imp=sorted({m.split('.')[0] for m in re.findall(r'^\s*(?:import|from)\s+([\w.]+)',src,re.M)}|{m.strip().split(' ')[0].split('.')[0] for l in re.findall(r'^\s*import\s+(.+)$',src,re.M) for m in l.split(',')})
    n=sum(len(NUMBER.findall(''.join(o.get('text') or o.get('data',{}).get('text/plain') or []))) for c in nb['cells'] if c['cell_type']=='code' for o in c['outputs'])
    print(f"\n### {r['number']} {r['repository']} | {r['notebook']} | {r['date'][:10]} py{r['python_in_file']} {float(r['study_seconds']):.0f}s study={r['study']} {r['size_kb']//1000}MB saved numbers={n}")
    print('imports',imp); print('magics',re.findall(r'^\s*[!%].*',src,re.M)[:6]); print('files',re.findall(r'''["']([^"'\n]+\.(?:csv|xlsx?|txt|h5ad?|pkl|npy|db|tsv|dat|sav|joblib|gz|mtx|json))["']''',src)[:8], 'urls',re.findall(r'https?://[^\s"\')]+',src)[:3], 'random',bool(re.search(r'random|seed|rvs',src)))
    for f in rf.get(rp[r['repository']]['id'],[]): print('  req',f['name'],'::',re.sub(r'\s+',' ',f['content'] if 'setup' not in f['name'] else ' '.join(re.findall(r'(?:install_requires|python_requires)[^\]]*\]?',f['content'],re.S)))[:420])
