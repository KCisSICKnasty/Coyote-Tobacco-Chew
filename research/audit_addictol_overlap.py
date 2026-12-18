import concurrent.futures
import hashlib
import json
import re
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parent
index = json.loads((root/'addictol-tree-audit.json').read_text())
commit = index['commit']
paths = [p for p in index['paths'] if (p.startswith('Addictol/Source/') or p.startswith('Addictol/Include/')) and p.endswith(('.cpp','.h'))] + ['data/F4SE/Plugins/Addictol.toml','CHANGELOG.md']
needles = {'laser_terms':re.compile(r'laser.?musket|never.?ending',re.I),'water_terms':re.compile(r'in.?water.?pickup|water.?pickup',re.I),'candidate_addresses':re.compile(r'0x0*(?:cce84d|cce670|c81052|c80cc2|dfd9f4|c4887d)\b',re.I)}

def inspect(path):
    url = f'https://raw.githubusercontent.com/Dear-Modding-FO4/Addictol/{commit}/{path}'
    try:
        req = urllib.request.Request(url,headers={'User-Agent':'KC-Coyote-Reference-Audit'})
        raw = urllib.request.urlopen(req,timeout=30).read()
        source = raw.decode('utf-8-sig')
        hits = [{'category':name,'line':i} for i,line in enumerate(source.splitlines(),1) for name,pattern in needles.items() if pattern.search(line)]
        return {'path':path,'url':url,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'matches':hits}
    except Exception as error:
        return {'path':path,'error':str(error)}

with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
    rows = list(pool.map(inspect,paths))
report = {'repository':'https://github.com/Dear-Modding-FO4/Addictol','commit':commit,'scope':'Reference-only textual scan of pinned source/header files, config and changelog; no upstream implementation copied into Coyote. No textual match does not prove hook or behavior disjointness; indirect relocations/calls and runtime modifications remain to inspect.','files':rows,'errors':sum('error' in row for row in rows),'hits':[row for row in rows if row.get('matches')],'native_compatibility_proven':False}
(root/'addictol-overlap-audit.json').write_text(json.dumps(report,indent=2))
print(json.dumps({'commit':commit,'files':len(rows),'errors':report['errors'],'hits':report['hits']},indent=2))
