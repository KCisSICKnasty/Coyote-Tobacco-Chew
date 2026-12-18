from pathlib import Path
import json,re,struct
root=Path(__file__).resolve().parents[1]
s=(root/'native/src/water_pickup.h').read_text()
block=s.split('expected{',1)[1].split('};',1)[0]
expected=bytes(int(v,16) for v in re.findall(r'0x([0-9A-Fa-f]{2})',block))
rva=int(re.search(r'constexpr std::size_t rva = (0x[0-9A-Fa-f]+)',s).group(1),16)
evidence=json.loads((root/'research/installed-runtime-bytes.json').read_text())
assert evidence['version']==[1,11,240,0]
assert expected==bytes.fromhex(next(x['bytes'] for x in evidence['sites'] if int(x['rva'],16)==rva))
assert len(expected)==24 and expected[:2]==bytes.fromhex('0f85')
patched=expected[:2]+b'\0'*4+expected[6:]
assert len(patched)==len(expected) and patched[6:]==expected[6:]
assert rva+6+struct.unpack_from('<i',patched,2)[0]==rva+6
assert rva+6+struct.unpack_from('<i',expected,2)[0]==0xC81115
assert '[Fixes]' in (root/'native/coyotetobaccochew.ini').read_text()
assert 'InWaterPickup=0' in (root/'native/coyotetobaccochew.ini').read_text()
report={'status':'passed','checks':['C++ expected bytes equal installed AE240 PE evidence','exact 24-byte signature','only four branch displacement bytes changed','patched conditional branch converges on fallthrough','original branch target 0xC81115','experimental module defaults off'],'limitations':'Read-only static verification, not compilation, live-memory safety validation or gameplay testing','source_credit':'psydel; F4SE Team; Nukem9','target_runtime':'1.11.240.0'}
(root/'research/water-patch-verification.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report))
