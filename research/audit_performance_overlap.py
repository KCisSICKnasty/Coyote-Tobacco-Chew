import hashlib
import json
import urllib.request
from pathlib import Path
root=Path(__file__).resolve().parent
index=json.loads((root/'addictol-tree-audit.json').read_text())
paths=['Addictol/Source/Modules/AdModuleIOCacher.cpp','Addictol/Include/Modules/AdModuleIOCacher.h','Addictol/Source/Modules/AdModuleFasterWorkshop.cpp','Addictol/Source/Modules/AdModuleFacegen.cpp','data/F4SE/Plugins/Addictol.toml']
rows=[]
terms=['cache','createfile','no_buffering','readfile','flush','workshop','facegen']
for path in paths:
    url=f'https://raw.githubusercontent.com/Dear-Modding-FO4/Addictol/{index["commit"]}/{path}'
    raw=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'KC-Coyote-Reference-Audit'}),timeout=30).read()
    lines=raw.decode('utf-8-sig').splitlines()
    rows.append({'path':path,'url':url,'sha256':hashlib.sha256(raw).hexdigest(),'lines':len(lines),'term_line_numbers':{term:[i for i,line in enumerate(lines,1) if term in line.lower()] for term in terms}})
report={'date':'2026-10-19','scope':'Pinned Addictol reference discovery only. Keyword coverage does not prove identical behavior or hook disjointness. No source implementation copied.','commit':index['commit'],'files':rows,'candidates':[{'name':'Disk Cache Enabler','url':'https://www.nexusmods.com/fallout4/mods/74841','author':'Archost; Fallout 4 backport uploaded by enpinion','license':'ISC with copyright and permission notice retained','documented_runtime':'1.10.163 Steam/GOG','decision':'defer implementation pending exact IOCacher overlap and owned runtime instruction analysis','performance_claim_verified_here':False}],'compiled_performance_modules':0,'game_benchmark_completed':False}
(root/'performance-intake.json').write_text(json.dumps(report,indent=2))
print(json.dumps({'files':len(rows),'commit':index['commit'],'compiled_performance_modules':0}))
