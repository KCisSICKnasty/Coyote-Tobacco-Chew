import ctypes as C
import hashlib
import json
import struct
from pathlib import Path

root=Path(__file__).resolve().parent
class Plan(C.Structure):
    _fields_=[('thunk',C.c_ubyte*35),('branch',C.c_ubyte*7),('pointer',C.c_ubyte*8)]
assert C.sizeof(Plan)==50
library=C.WinDLL(str(root/'build/laser-plan-tests.dll'))
plan=library.CoyoteLaserPlan
plan.argtypes=[C.c_uint32,C.c_uint64,C.c_uint64,C.POINTER(C.c_ubyte),C.c_uint64,C.c_uint64,C.POINTER(Plan)]
plan.restype=C.c_bool
signature=bytes.fromhex('33c0448be0eb1d84c07506384424407413448be2b800000000442ba5e8000000')
base=0x140000000;size=0x4000000;site=base+0xCCE84D;thunk=base+size+0x1000;slot=thunk+0x100

def build(data=signature,runtime=0x010B0F00,image_base=base,image_size=size,code=thunk,pointer=slot):
    output=Plan.from_buffer_copy(bytes([0xA5])*50)
    source=(C.c_ubyte*32).from_buffer_copy(data)
    ok=plan(runtime,image_base,image_size,source,code,pointer,C.byref(output))
    if not ok:
        assert bytes(output)==bytes([0xA5])*50
    return ok,output

ok,output=build();assert ok
assert bytes(output.thunk[:27]).hex()=='8b5424588995e80000008995d8000000ba00000000ff2500000000'
assert struct.unpack('<Q',bytes(output.thunk[27:]))[0]==site+7
assert struct.unpack('<Q',bytes(output.pointer))[0]==thunk
assert bytes(output.branch[:2])==b'\xff\x25' and output.branch[6]==0x90
assert site+6+struct.unpack('<i',bytes(output.branch[2:6]))[0]==slot
count=0
for offset in range(32):
    for value in range(256):
        if value==signature[offset]:continue
        changed=signature[:offset]+bytes([value])+signature[offset+1:]
        assert not build(changed)[0]
        count+=1
for delta,expected in [(0,True),(0x7FFFFFFF,True),(0x80000000,False),(-0x80000000,True),(-0x80000001,False)]:
    ok,result=build(pointer=site+6+delta)
    assert ok==expected
    if ok:assert struct.unpack('<i',bytes(result.branch[2:6]))[0]==delta
rejections=[{'runtime':0},{'runtime':0x010B0DD0},{'runtime':0x010A3D80},{'image_base':0},{'image_base':0xFFFFFFFFFFFFFFF0},{'image_size':0xCCE84D+31},{'code':0},{'pointer':0},{'code':0xFFFFFFFFFFFFFFF0},{'pointer':0xFFFFFFFFFFFFFFFC}]
for case in rejections:assert not build(**case)[0]
source=(C.c_ubyte*32).from_buffer_copy(signature)
assert not plan(0x010B0F00,base,size,source,thunk,slot,None)
output=Plan();assert not plan(0x010B0F00,base,size,None,thunk,slot,C.byref(output))
report={'status':'passed','signature_mutations_rejected':count,'range_boundary_cases':5,'other_rejections':len(rejections)+2,'generated_thunk_matches_synthetic_execution_test':True,'production_module_integrated':False,'game_tested':False,'scope':'Compiled planner only: no allocations, protection changes, memory hooks or game writes. Standalone detection, allocation provenance/protection, race-safe commit and full Addictol binary overlap checks remain.','dll_sha256':hashlib.sha256((root/'build/laser-plan-tests.dll').read_bytes()).hexdigest()}
(root.parents[1]/'research/laser-plan-test.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report))
commit=library.CoyoteLaserCommitScenario
commit.argtypes=[C.c_uint32];commit.restype=C.c_uint32
expected_results=[1,0,0,2,3,4,5,6,6,0,0,0,0,0]
for scenario,wanted in enumerate(expected_results):
    actual=commit(scenario)
    assert actual!=0xFFFFFFFF and actual&0xFF==wanted,(scenario,hex(actual),wanted)
    assert bool(actual&0x1000000)==(scenario==0),(scenario,hex(actual))
    if wanted==0:assert not actual&0xFFFF00
report['mock_commit_scenarios']=len(expected_results)
report['scope']='Compiled planner and synthetic buffer commit/rollback callbacks only. No Windows memory protection or game memory writes. Startup threading, real allocation/protection provenance, standalone detection and exact runtime hook compatibility remain unvalidated.'
(root.parents[1]/'research/laser-plan-test.json').write_text(json.dumps(report,indent=2))
print('Synthetic commit/rollback scenarios passed:',len(expected_results))
