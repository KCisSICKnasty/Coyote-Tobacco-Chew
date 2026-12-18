import ctypes as C
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'build/ae240-development'
policy=C.WinDLL(str(out/'policy-tests.dll'))
classify=policy.CoyoteTestClassify
classify.argtypes=[C.POINTER(C.c_ubyte)];classify.restype=C.c_int
original=bytes.fromhex('0f85bd0000008b4310c1e817a8010f85af000000d1e9f6c1')
patched=original[:2]+bytes(4)+original[6:]
def state(data):return classify((C.c_ubyte*24).from_buffer_copy(data))
assert state(original)==1 and state(patched)==2 and classify(None)==-1
mutations=0
for golden in [original,patched]:
 for pos in range(24):
  for value in range(256):
   if golden[pos]==value:continue
   changed=golden[:pos]+bytes([value])+golden[pos+1:]
   expected=1 if changed==original else 2 if changed==patched else 0
   assert state(changed)==expected,(pos,value)
   mutations+=1
qml_site=policy.CoyoteTestQuestMarkerSiteClassify
qml_site.argtypes=[C.POINTER(C.c_ubyte),C.c_uint32,C.c_uint32];qml_site.restype=C.c_int
qml_profile=policy.CoyoteTestQuestMarkerProfileClassify
qml_profile.argtypes=[C.POINTER(C.c_ubyte),C.POINTER(C.c_ubyte),C.c_uint32];qml_profile.restype=C.c_int
ae240_s0=bytes.fromhex('837930300f8384010000498d4b084989')
ae240_s1=bytes.fromhex('837f3010733d498b0ee899a4c9ff84c0')
ae221_s0=bytes.fromhex('837930300f8384010000498d4b084989')
ae221_s1=bytes.fromhex('837f3010733d498b0ee889a4c9ff84c0')
ng_s0=bytes.fromhex('837930300f8384010000498d4b084989')
ng_s1=bytes.fromhex('837f3010733d498b0ee879a2c9ff84c0')
def qbuf(b): return (C.c_ubyte*16).from_buffer_copy(b)
def qpatched(b): return b[:3]+bytes([0x7F])+b[4:]
qml_mutations=0
for prof,(s0,s1) in enumerate([(ae221_s0,ae221_s1),(ae240_s0,ae240_s1),(ng_s0,ng_s1)]):
 for site_idx,s in enumerate([s0,s1]):
  assert qml_site(qbuf(s),prof,site_idx)==1
  assert qml_site(qbuf(qpatched(s)),prof,site_idx)==2
  for pos in range(16):
   for val in (0x00,0x01,0x7F,0xFF):
    if s[pos]==val: continue
    c=s[:pos]+bytes([val])+s[pos+1:]
    exp=1 if c==s else 2 if c==qpatched(s) else 0
    assert qml_site(qbuf(c),prof,site_idx)==exp
    qml_mutations+=1
 assert qml_profile(qbuf(s0),qbuf(s1),prof)==1
 assert qml_profile(qbuf(qpatched(s0)),qbuf(qpatched(s1)),prof)==2
 assert qml_profile(qbuf(qpatched(s0)),qbuf(s1),prof)==3
 assert qml_profile(qbuf(s0),qbuf(qpatched(s1)),prof)==3
 assert qml_profile(qbuf(s0[:3]+b'\x7F'+s0[4:8]+bytes([s0[8]^1])+s0[9:]),qbuf(s1),prof)==0
assert qml_profile(qbuf(ae240_s0),qbuf(ae240_s1),2)==0 and qml_profile(qbuf(ng_s0),qbuf(ng_s1),1)==0
assert qml_site(qbuf(ng_s0),3,0)==-1
water_rva=policy.CoyoteTestWaterRva;water_rva.argtypes=[C.c_uint32];water_rva.restype=C.c_uint64
laser_rva=policy.CoyoteTestLaserRva;laser_rva.argtypes=[C.c_uint32];laser_rva.restype=C.c_uint64
site_tables={0x010A0A30:(0xD960C2,0),0x010A3D80:(0xBFB082,0xC4887D),0x010B0DD0:(0xC80CC2,0xCCE4BD),0x010B0F00:(0xC81052,0xCCE84D),0x010B0DC0:(0,0),0x010B0F10:(0,0),0x010A3D81:(0,0),0:(0,0)}
for rt,(w,l) in site_tables.items():assert water_rva(rt)==w and laser_rva(rt)==l,(hex(rt),hex(water_rva(rt)),hex(laser_rva(rt)))
assert qml_site(None,0,0)==-1 and qml_profile(None,qbuf(ae240_s1),1)==-1
class Info(C.Structure):_fields_=[('version',C.c_uint32),('name',C.c_char_p),('pluginVersion',C.c_uint32)]
class Message(C.Structure):_fields_=[('sender',C.c_char_p),('type',C.c_uint32),('length',C.c_uint32),('data',C.c_void_p)]
Callback=C.CFUNCTYPE(None,C.POINTER(Message))
Listen=C.CFUNCTYPE(C.c_bool,C.c_uint32,C.c_char_p,Callback)
class Messaging(C.Structure):_fields_=[('version',C.c_uint32),('listen',Listen),('dispatch',C.c_void_p),('events',C.c_void_p)]
Query=C.CFUNCTYPE(C.c_void_p,C.c_uint32)
GetHandle=C.CFUNCTYPE(C.c_uint32)
class Extender(C.Structure):_fields_=[('version',C.c_uint32),('runtime',C.c_uint32),('editorVersion',C.c_uint32),('isEditor',C.c_uint32),('query',Query),('handle',GetHandle),('release',C.c_void_p),('info',C.c_void_p)]
class Version(C.Structure):_fields_=[('dataVersion',C.c_uint32),('pluginVersion',C.c_uint32),('name',C.c_char*256),('author',C.c_char*256),('address',C.c_uint32),('structure',C.c_uint32),('runtimes',C.c_uint32*16),('extenderRequired',C.c_uint32),('nonBreaking',C.c_uint32),('breaking',C.c_uint32),('reserved',C.c_ubyte*512)]
assert C.sizeof(Version)==1116 and C.sizeof(Extender)==48
plugin=C.WinDLL(str(out/'coyotetobaccochew.dll'))
version=Version.in_dll(plugin,'F4SEPlugin_Version')
assert version.name==b'coyotetobaccochew' and version.author==b'kcissicknasty'
assert version.structure==6 and version.address==7
assert list(version.runtimes)==[0]*16
query=plugin.F4SEPlugin_Query;query.argtypes=[C.POINTER(Extender),C.POINTER(Info)];query.restype=C.c_bool
load=plugin.F4SEPlugin_Load;load.argtypes=[C.POINTER(Extender)];load.restype=C.c_bool
assert not query(None,None) and not load(None)
nullquery=Query(lambda _:None)
gethandle=GetHandle(lambda:1)
ext=Extender(0,0x010B0F00,0,0,nullquery,gethandle,None,None);info=Info()
assert query(C.byref(ext),C.byref(info)) and info.name==b'coyotetobaccochew'
for runtime in [0x010A0A30,0x010A3D80,0x010B0DC0,0x010B0F10]:
 ext.runtime=runtime
 assert query(C.byref(ext),C.byref(info)) and not load(C.byref(ext))
ext.runtime=0x010B0DD0
assert query(C.byref(ext),C.byref(info))
ext.runtime=0x010B0F00;ext.isEditor=1
assert not query(C.byref(ext),C.byref(info)) and not load(C.byref(ext))
ext.isEditor=0
assert not load(C.byref(ext))
callbacks=[]
@Listen
def reject(handle,sender,callback):return False
messaging=Messaging(1,reject,None,None)
querymsg=Query(lambda ident:C.addressof(messaging) if ident==1 else None)
ext.query=querymsg
assert not load(C.byref(ext))
@Listen
def listen(handle,sender,callback):
 assert handle==1 and sender==b'F4SE'
 callbacks.append(callback);return True
messaging.listen=listen
config=out/'coyotetobaccochew.ini';backup=config.read_bytes()
try:
 config.write_text('[General]\nEnabled=0\n[Fixes]\nInWaterPickup=1\n')
 assert load(C.byref(ext)) and len(callbacks)==1
 assert not load(C.byref(ext))
 callback=callbacks[0]
 callback(None)
 wrong=Message(b'F4SE',0,0,None);callback(C.byref(wrong))
 msg=Message(b'F4SE',1,0,None);callback(C.byref(msg))
 assert 'InWaterPickup: disabled' in (out/'coyotetobaccochew.log').read_text()
 config.write_text('[General]\nEnabled=1\n[Fixes]\nInWaterPickup=1\n')
 previous=(out/'coyotetobaccochew.log').read_bytes();callback(C.byref(msg))
 assert (out/'coyotetobaccochew.log').read_bytes()==previous
finally:config.write_bytes(backup)
memory=C.WinDLL(str(out/'memory-tests.dll'))
scenario=memory.CoyoteTestMemoryScenario
scenario.argtypes=[C.c_uint32];scenario.restype=C.c_uint32
expected={0:2|(2<<8)|(1<<16),1:1,2:1,3:1,4:1,5:1,6:1,7:2,8:0,9:1|(1<<8),10:0|(2<<8),11:2|(2<<8)|(1<<16),12:2|(2<<8)|(1<<16),13:1,14:2|(2<<8)|(1<<16),15:0}
for case,result in expected.items():assert scenario(case)==result,(case,scenario(case),result)
laser=memory.CoyoteTestLaserScenario
laser.argtypes=[C.c_uint32];laser.restype=C.c_uint32
laser_expected={0:1|(2<<8)|(3<<16)|(2<<24),1:0,2:0,3:0,4:0,5:0,6:0,8:2,9:(1<<8)|(2<<16)|(2<<24),10:2|(2<<8)|(2<<16)|(2<<24),11:(1<<16)|(2<<24),12:(3<<8)|(4<<16)|(2<<24),13:0,14:0,16:(2<<24),17:(2<<24),18:(2<<24)}
for case,result in laser_expected.items():
    actual=laser(case)
    assert actual==result,('laser',case,actual,result)
qml_scenario=memory.CoyoteTestQuestMarkerScenario
qml_scenario.argtypes=[C.c_uint32];qml_scenario.restype=C.c_uint32
qml_expected={
 0:2|(4<<8)|(2<<16),
 1:2|(4<<8)|(2<<16),
 2:1,
 3:1,
 4:2,
 5:0,
 6:3,
 7:1,
 8:1,
 9:1,
 109:1|(1<<8),
 110:1|(3<<8),
 112:0|(4<<8),
 113:1|(8<<8)|(4<<16),
}
for case,result in qml_expected.items():
 actual=qml_scenario(case)
 assert actual==result,('qml',case,actual,result)
report={'status':'passed','native_signature_mutation_cases':mutations,'quest_marker_limit_mutation_cases':qml_mutations,'quest_marker_limit_mock_cases':len(qml_expected),'mock_memory_cases':len(expected),'integrated_laser_mock_cases':len(laser_expected),'checks':['original and patched signatures classified','unknown signatures rejected','null pointers handled','F4SE metadata ABI and OG/NG/AE independence flags','all non-editor runtimes accepted; editor rejected','AE221 alternate site patched without changing AE240 site','AE221 conflicting bytes rejected','editor rejected','missing messaging rejected','failed listener rejected','listener registered','master disable respected','PostPostLoad dispatch only once','QuestMarkerLimitFix gated to NG984/AE221/AE240; OG/AE191/unknown rejected; two-site verify+atomic write+rollback covered by mock','per-runtime site tables match Steamless-unpacked OG/NG and AE221/AE240 scans','cross-profile bytes rejected'],'runtime_site_table_cases':8,'game_tested':False,'memory_patch_executed':False,'limitations':['Mock F4SE host, not the game','Real game memory/protection behavior not exercised; write path tested with mocked OS calls','NG: engine fixes only; OG: InWaterPickup only; record fixes AE only','QuestMarkerLimitFix experimental/default-off; NG984/AE221/AE240; 127-marker structural safety not proven']}
(out/'test-results.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
