import json,re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'F4SE-Vibe'/'BethesdaGhidraScripts'/'extern'/'CommonLibF4'/'include'/'RE'
file_header=BASE/'T'/'TESFile.h'
handler_header=BASE/'T'/'TESDataHandler.h'
f=file_header.read_text();h=handler_header.read_text()
def full(index,local):return ((index<<24)|local)&0xFFFFFFFF
def light(index,local):return 0xFE000000|(index<<12)|local
assert re.search(r'std::uint8_t\s+compileIndex',f)
assert re.search(r'compileIndex\s*<<\s*24',h)
assert re.search(r'smallFileCompileIndex\s*<<\s*12',h)
assert full(0xFE,0x001234)==light(1,0x234)
assert full(0x100,0x800)==full(0,0x800)
assert len({full(i,0x800) for i in range(254)})==254
report={
    'author':'kcissicknasty',
    'status':'Static feasibility probe; no executable or save changes',
    'evidence':[str(file_header),str(handler_header)],
    'observed_full_index_storage':'uint8_t',
    'observed_form_id_encoding':'compileIndex << 24; light index << 12',
    'full_namespaces_below_FE':254,
    'FE_collision_example':{'full_FE_local_001234':f'{full(0xFE,0x001234):08X}','light_001_local_234':f'{light(1,0x234):08X}'},
    'overflow_collision_example':{'attempted_full_100_local_800':f'{full(0x100,0x800):08X}','full_00_local_800':f'{full(0,0x800):08X}'},
    'conclusion':'Changing only a plugin-count check cannot safely extend the observed identifier scheme. This does not prove that a redesigned loader or stable virtual namespace is impossible.',
    'unverified':['Actual loader and save code on every target runtime','Possible virtual plugin identities and stable FormID mapping','F4SE/Papyrus external API compatibility','Unknown plugin-local IDs embedded in third-party DLLs','Serialization and save migration','Cross-plugin masters, VMAD, CTDA, OMOD and fragment-script references']
}
out=Path(__file__).with_name('plugin-limit-feasibility.json');out.write_text(json.dumps(report,indent=2))
print(json.dumps({'checks_passed':6,'safe_uncap_implemented':False,'report':str(out)}))
