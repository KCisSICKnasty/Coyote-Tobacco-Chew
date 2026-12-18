from pathlib import Path
import csv,json,sys,hashlib,collections
ROOT=Path('/mnt/d/Claude');PROJECT=ROOT/'coyote tobacco chew';B=ROOT/'Working Notes/Cleanup 2026-10-18'
sys.path.insert(0,str(ROOT/'MERGEnasty/src'))
from mergenasty.esp.binary import load_plugin
moves={x['source']:x['destination'] for x in json.loads((B/'move-plan.json').read_text())}
for name in ['duplicate-results.json','archive-duplicate-results.json']:
 for x in json.loads((B/name).read_text())['removed']:moves[x['deleted']]=x['kept']
def relocated(p):
 s=str(p)
 for _ in range(8):
  if Path(s).exists():return Path(s)
  changed=False
  for parent in [Path(s),*Path(s).parents]:
   if str(parent) in moves:s=moves[str(parent)]+s[len(str(parent)):];changed=True;break
  if not changed:break
 return None
rows=list(csv.DictReader((PROJECT/'research/source-manifest-audit.csv').open()))
results=[]
for row in rows:
 candidates=[]
 if row['project']=='Necessity':
  for base in [ROOT/'necessity-build-kit/work/mods',ROOT/'necessity-build-kit/temp_extract/mods',ROOT]:candidates.append(base/row['source_package']/row['plugin'])
  candidates.append(ROOT/'necessity'/Path(row['plugin']).name)
 else:candidates.append(ROOT/'ccccc'/row['source_package']/row['plugin'])
 path=next((q for p in candidates if (q:=relocated(p)) and q.is_file()),None)
 item={**row,'path':str(path) if path else None}
 if path and path.suffix.lower() in {'.esp','.esm','.esl'}:
  try:
   raw=path.read_bytes();plugin=load_plugin(raw,path.name);counts=collections.Counter();sample=[]
   for record in plugin.iter_records():
    counts[record.type.decode(errors='replace')]+=1
    if len(sample)<8:
     edid=record.find(b'EDID');sample.append({'type':record.type.decode(errors='replace'),'form_id':f'{record.form_id:08X}','editor_id':edid.rstrip(b'\0').decode(errors='replace') if edid else ''})
   item.update({'status':'parsed','sha256':hashlib.sha256(raw).hexdigest(),'masters':plugin.masters,'record_types':dict(counts),'record_count':sum(counts.values()),'sample':sample,'native_port_review':'Records parsed only; runtime layouts, conflict handling and exact permissions unverified'})
  except Exception as error:item.update({'status':'parse_error','error':type(error).__name__+':'+str(error)[:200]})
 elif path:item['status']='native_binary_requires_source_and_licence'
 else:item['status']='source_path_unresolved'
 results.append(item)
 if len(results)%25==0:print('AUDITED',len(results),flush=True)
(PROJECT/'research/source-record-audit.json').write_text(json.dumps(results,indent=2))
summary={'rows':len(results),'status':dict(collections.Counter(x['status'] for x in results)),'project':dict(collections.Counter(x['project'] for x in results)),'admitted_new_native_modules':0,'scope':'Read-only structural audit; not proof of runtime port feasibility or reuse permission'}
(PROJECT/'research/source-record-summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary),flush=True)
