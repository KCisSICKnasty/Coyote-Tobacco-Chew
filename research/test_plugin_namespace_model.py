import json
from pathlib import Path

def vanilla_full(slot,local):
    if not 0<=slot<254 or not 0<=local<=0xffffff:raise ValueError('Outside full plugin namespace')
    return slot<<24|local

def medium(slot,local,fd_reserved):
    if not fd_reserved or not 0<=slot<256 or not 0<=local<=0xffff:raise ValueError('Unsafe hypothetical medium namespace')
    return 0xfd000000|slot<<16|local

count=0
for slot in [0,1,252,253]:
    for local in [0,0x800,0xffff,0xffffff]:
        value=vanilla_full(slot,local);assert value>>24==slot and value&0xffffff==local;count+=1
for slot in [254,255,256,4096,-1]:
    try:vanilla_full(slot,0x800)
    except ValueError:count+=1
    else:raise AssertionError('Invalid full slot accepted')
assert ((256&0xff)<<24|0x800)==vanilla_full(0,0x800);count+=1
for slot in range(256):
    for local in [0,0x800,0xffff]:
        value=medium(slot,local,True);assert value>>24==0xfd and value>>16&0xff==slot and value&0xffff==local;assert value>>24 not in (0xfe,0xff);count+=1
for slot,local,reserved in [(0,0x800,False),(256,0x800,True),(-1,0x800,True),(0,0x10000,True)]:
    try:medium(slot,local,reserved)
    except ValueError:count+=1
    else:raise AssertionError('Unsafe candidate accepted')
assert medium(0,0x800,True)==vanilla_full(253,0x800);count+=1
report={'scope':'Pure integer namespace model only, no engine patch, executable scan, serialization implementation or extra plugin loading','cases_passed':count,'verified_model_findings':['Full slot256 truncated to8bits collides with slot0','Hypothetical medium FD namespace collides with existing full FD and must reserve it','Hypothetical medium IDs do not overlap FE light or FF dynamic IDs when FD is reserved'],'hypothetical_capacity':{'remaining_full_slots':253,'medium_slots':256,'local_ids_per_medium':65536},'production_implemented':False,'game_tested':False}
Path(__file__).with_name('plugin-namespace-model-test.json').write_text(json.dumps(report,indent=2)+'\n');print(count,'integer namespace cases passed; no game support demonstrated.')
