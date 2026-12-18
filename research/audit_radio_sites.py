import hashlib
import json
import re
import struct
import subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
project=ROOT/'coyote tobacco chew'
source=project/'source-mods/93057/source/FixRadioSubtitle/InterReloc.cpp'
text=source.read_text()
exe=Path('/mnt/d/SteamLibrary/steamapps/common/Fallout 4/Fallout4.exe')
raw=exe.read_bytes();pe=struct.unpack_from('<I',raw,0x3c)[0]
if raw[pe:pe+4]!=b'PE\0\0' or struct.unpack_from('<H',raw,pe+4)[0]!=0x8664:raise ValueError('Unsupported PE')
optional=pe+24;optional_size=struct.unpack_from('<H',raw,pe+20)[0]
if struct.unpack_from('<H',raw,optional)[0]!=0x20b:raise ValueError('Unsupported PE format')
base=struct.unpack_from('<Q',raw,optional+24)[0];count=struct.unpack_from('<H',raw,pe+6)[0];sections=[]
for i in range(count):
    offset=optional+optional_size+40*i
    name=raw[offset:offset+8].rstrip(b'\0').decode();vs,rva,size,start=struct.unpack_from('<IIII',raw,offset+8);flags=struct.unpack_from('<I',raw,offset+36)[0]
    sections.append((name,rva,size,start,flags))
def read(rva,n):
    section=next(s for s in sections if s[1]<=rva and rva+n<=s[1]+s[2])
    start=section[3]+rva-section[1]
    return raw[start:start+n],section
rows=[]
for name in ['GetDistanceSquared_Dest','HasRadioData_Dest','SubtitleLongCheck_Dest','SubtitleWideCheck_Dest','IsPlayerListening']:
    match=re.search(r'GetAddrFromVars\('+re.escape(name)+r',\s*([^;]+?)\);',text)
    if not match:raise ValueError('Missing source address '+name)
    addresses=[int(x.strip(),16) for x in match.group(1).split(',')]
    if len(addresses)!=4:raise ValueError('Unknown runtime address table')
    rva=addresses[3];data,section=read(rva,32)
    if not section[4]&0x20000000:raise ValueError('Nonexecutable hook')
    disassembly=subprocess.run(['objdump','-d','-Mintel',f'--start-address={base+rva}',f'--stop-address={base+rva+64}',str(exe)],check=True,text=True,capture_output=True).stdout
    row={'name':name,'source_rva_ae240':hex(rva),'section':section[0],'signature32':data.hex(),'signature_occurrences':raw.count(data),'disassembly':disassembly,'hook_kind':'direct call5' if data[0]==0xe8 else 'virtual call6' if data[:2]==b'\xff\x90' else 'function entry' if name=='IsPlayerListening' else 'unclassified'}
    if data[0]==0xe8:
        target=rva+5+struct.unpack_from('<i',data,1)[0];target_bytes,target_section=read(target,24)
        row.update(original_call_target_rva=hex(target),original_target_section=target_section[0],original_target_signature24=target_bytes.hex(),target_executable=bool(target_section[4]&0x20000000))
    rows.append(row)
report={'scope':'Static source-selected AE240 instruction audit only; no compiled module, live writes or ABI/game validation. Not a relocation database for other runtimes.','permission':'Approved local source93057: psydel, F4SE Team, Nukem9; modify/assets with credit, no sale, DP allowed','source':str(source),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'exe':str(exe),'exe_sha256':hashlib.sha256(raw).hexdigest(),'sites':rows,'remaining_gates':['Exact radio/world-location/subtitle object ABI on AE240','Full Addictol and active-plugin hook/behavior compatibility','Current-source null/config/lifecycle review','All four hooks must install as a checked transaction with original-call preservation','Isolated radio/ambient/dialogue subtitle and HUD testing'],'compiled_module':False}
(project/'research/radio-site-audit.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps([{k:v for k,v in r.items() if k!='disassembly'} for r in rows],indent=2))
