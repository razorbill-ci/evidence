import json,glob
from collections import Counter
from pathlib import Path
from compare import compare
for d in sorted(Path('results').iterdir()):
    L=lambda k:[json.loads(p.read_text(encoding='utf-8')) for p in sorted(d.glob(k+'-*.json'))]
    old=L('old'); print('##',d.name,'old',Counter(r['status'] for r in old),(old[0]['error'] or '')[:200] if old else '')
    if not old or any(r['status']!='finished' for r in old): continue
    for k in('self','numpy2','numpy1','all'):
        new=L(k); st=Counter(r['status'] for r in new)
        if not new or set(st)!={'finished'}: print('  ',k,dict(st),(new[0]['error'] or '').strip()[:170].replace('\n',' ') if new else ''); continue
        c=compare(old,new); m=c['moved']
        print('  ',k,'finished compared',c['compared'],'varies in old',c['varies_in_old_version'],'moved',len(m),'of these last digits',sum(x['last_digits'] for x in m),'changed form',c['changed_form'],'unsteady',c['unsteady_form'])
        for x in m[:4]: print('       ',x['cell'],x['position'],x['old'][:3],'->',x['new'],f"{x['relative']:.2g}")
