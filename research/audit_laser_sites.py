import hashlib
import json
import struct
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
project = ROOT / 'coyote tobacco chew'
inputs = [('OG163', ROOT / 'F4SE-Vibe/BethesdaGhidraScripts-git/exes/f4/og/Fallout4.exe', 0xDFD9F4, 6), ('AE240', Path('/mnt/d/SteamLibrary/steamapps/common/Fallout 4/Fallout4.exe'), 0xCCE84D, 7)]
rows = []
for runtime, path, rva, overwrite in inputs:
    raw = path.read_bytes()
    pe = struct.unpack_from('<I', raw, 0x3C)[0]
    if raw[pe:pe+4] != b'PE\0\0':
        raise ValueError('Not a PE')
    machine, count = struct.unpack_from('<HH', raw, pe+4)
    optional = pe + 24
    opt_size = struct.unpack_from('<H', raw, pe+20)[0]
    if machine != 0x8664 or struct.unpack_from('<H', raw, optional)[0] != 0x20B:
        raise ValueError('Not AMD64 PE32+')
    base = struct.unpack_from('<Q', raw, optional+24)[0]
    sections = []
    for i in range(count):
        offset = optional + opt_size + i*40
        name = raw[offset:offset+8].rstrip(b'\0').decode()
        virtual_size, virtual_rva, size, file_offset = struct.unpack_from('<IIII', raw, offset+8)
        flags = struct.unpack_from('<I', raw, offset+36)[0]
        sections.append((name,virtual_rva,size,file_offset,flags))
    section = next(s for s in sections if s[1] <= rva and rva+48 <= s[1]+s[2])
    if not section[4] & 0x20000000:
        raise ValueError('Hook not in executable section')
    start = section[3]+rva-section[1]
    signature = raw[start:start+32]
    dump = subprocess.run(['objdump','-d','-Mintel',f'--start-address={base+rva}',f'--stop-address={base+rva+48}',str(path)],capture_output=True,text=True,check=True).stdout
    expected = bytes.fromhex('448b642450' if runtime == 'OG163' else '8b542458')
    rows.append({'runtime_label':runtime,'path':str(path),'sha256':hashlib.sha256(raw).hexdigest(),'hook_rva':hex(rva),'upstream_overwrite_length':overwrite,'executable_section':section[0],'signature_32':signature.hex(),'signature_occurrences':raw.count(signature),'starts_with_thunk_load_diagnostic_only':signature.startswith(expected),'overwritten_bytes':signature[:overwrite].hex(),'disassembly':dump})
report = {'scope':'The upstream thunk intentionally replaces behavior rather than replaying these original bytes; a differing first instruction is not itself a hook failure. Read-only source-selected hook-site audit. No plugin changes, executable writes, game launch or proof of gameplay correctness. Runtime labels come from local reference layout; validate PE version resources separately before admitting a runtime. AE221 has no upstream site and is not guessed.','source':'source-mods/87257/local-source/Main.cpp and InterReloc.cpp','sites':rows,'native_module_implemented':False,'requires':['Exact instruction-boundary/control-flow review','Addictol hook overlap assessment','Verified F4SE trampoline ABI/runtime availability','Allocation, protection, range and failure-path tests','Isolated game validation']}
(project/'research/laser-site-audit.json').write_text(json.dumps(report,indent=2))
print(json.dumps([{k:v for k,v in r.items() if k!='disassembly'} for r in rows],indent=2))
print('\n'.join(r['disassembly'] for r in rows))
