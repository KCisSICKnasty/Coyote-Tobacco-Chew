import json
from pathlib import Path

def allocate(identities,previous=None):
    result=dict(previous or {})
    if len(set(result.values()))!=len(result):raise ValueError('Duplicate persisted tokens')
    if any(not 0x01000000<=v<0xfd000000 for v in result.values()):raise ValueError('Reserved token')
    used=set(result.values());cursor=0x01000000
    for owner,local in identities:
        if not owner or not 0<=local<=0xffffff:raise ValueError('Invalid logical identity')
        key=(owner.casefold(),local)
        if key in result:continue
        while cursor in used:cursor+=1
        if cursor>=0xfd000000:raise ValueError('Token space exhausted')
        result[key]=cursor;used.add(cursor)
    return result

def export(mapping):
    return json.dumps([[owner,local,token] for (owner,local),token in sorted(mapping.items())])

def restore(payload):
    rows=json.loads(payload);result={}
    for owner,local,token in rows:
        key=(owner.casefold(),local)
        if key in result:raise ValueError('Duplicate logical identity')
        result[key]=token
    return allocate([],result)

identities=[(f'synthetic{i:04}.esp',local) for i in range(600) for local in (0x800,0x123456,0xffffff)]
original=allocate(identities);checks=0
assert len(original)==1800;checks+=1
saved=restore(export(original));assert saved==original;checks+=1
reordered=allocate(reversed(identities),saved);assert reordered==original;checks+=1
removed=allocate(identities[600:],saved);assert removed==saved;checks+=1
added=allocate([('new.esp',0x800)],removed)
assert all(added[k]==v for k,v in original.items());checks+=1
assert added[('new.esp',0x800)] not in original.values();checks+=1
assert allocate([('SYNTHETIC0000.ESP',0x800)],saved)==saved;checks+=1
for bad in [{('a.esp',1):0xff000001},{('a.esp',1):0xfe000001},{('a.esp',1):1,('b.esp',1):1}]:
    try:allocate([],bad)
    except ValueError:checks+=1
    else:raise AssertionError('Unsafe mapping accepted')
assert original[('synthetic0599.esp',0x800)]>>24!=599;checks+=1
report={'model':'Opaque sparse token allocation with persistent logical filename/local-ID mapping','synthetic_plugins':600,'logical_forms':1800,'checks_passed':checks,'preserves_removed_identity_tombstones':True,'unchanged_prior_tokens_after_reorder_remove_add':True,'critical_limitation':'Vanilla/F4SE high-byte ownership decoding does not understand these opaque tokens. This model has no engine hooks and cannot load extra ESPs. Persistence tests are JSON roundtrips only, not Fallout saves.','production_implemented':False,'game_tested':False}
Path(__file__).with_name('virtual-form-identity-test.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
