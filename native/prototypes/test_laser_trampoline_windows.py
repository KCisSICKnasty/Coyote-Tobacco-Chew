import ctypes as C
import hashlib
import json
from pathlib import Path
root=Path(__file__).resolve().parent
path=root/'build/laser-trampoline-tests.dll';dll=C.WinDLL(str(path))
PoolFn=C.WINFUNCTYPE(C.c_void_p,C.c_uint32,C.c_uint64)
QueryFn=C.WINFUNCTYPE(C.c_void_p,C.c_uint32)
HandleFn=C.WINFUNCTYPE(C.c_uint32)
class Api(C.Structure):_fields_=[('version',C.c_uint32),('branch',C.c_void_p),('local',C.c_void_p)]
class Extender(C.Structure):_fields_=[('version',C.c_uint32),('runtime',C.c_uint32),('editorVersion',C.c_uint32),('isEditor',C.c_uint32),('query',C.c_void_p),('pluginHandle',C.c_void_p),('releaseIndex',C.c_void_p),('pluginInfo',C.c_void_p)]
class Registration(C.Structure):_fields_=[('handle',C.c_uint32),('api',C.c_void_p),('runtime',C.c_uint32)]
class Pools(C.Structure):_fields_=[('thunk',C.c_void_p),('slot',C.c_void_p)]
assert C.sizeof(Api)==24 and C.sizeof(Registration)==24 and C.sizeof(Extender)==48
capture=dll.Capture;capture.argtypes=[C.POINTER(Extender),C.POINTER(Registration)];capture.restype=C.c_uint32
acquire=dll.Acquire;acquire.argtypes=[C.POINTER(Registration),C.c_uint64,C.c_uint64,C.POINTER(C.c_ubyte),C.POINTER(Pools)];acquire.restype=C.c_uint32
state={};events=[];rows=[]
def ptr(fn):return C.cast(fn,C.c_void_p).value
@PoolFn
def branch(handle,size):events.append(('branch',handle,size));return state['slot']
@PoolFn
def local(handle,size):events.append(('local',handle,size));return state['thunk']
api=Api(1,ptr(branch),ptr(local))
@QueryFn
def query(interface):events.append(('query',interface));return None if state.get('no_api') else C.addressof(api)
@HandleFn
def handle():events.append(('handle',));return state.get('handle',42)
ext=Extender(1,0x010B0F00,0,0,ptr(query),ptr(handle),None,None)
expected=bytes.fromhex('33c0448be0eb1d84c07506384424407413448be2b800000000442ba5e8000000')
signature=(C.c_ubyte*32).from_buffer_copy(expected)
base=0x140000000;size=0x2000000
state.update(slot=base+0x2100000,thunk=base+0x2200000)
reg=Registration();assert capture(C.byref(ext),C.byref(reg))==1
assert events==[('query',7),('handle',)] and reg.handle==42
rows.append('load capture queries interface7 and captures handle once')
events.clear();pools=Pools();assert acquire(C.byref(reg),base,size,signature,C.byref(pools))==1
assert events==[('branch',42,8),('local',42,35)]
rows.append('allocation uses cached handle and exact F4SE pool sizes')
for name,change in [('unsupported runtime',lambda:setattr(ext,'runtime',0x010B0DD0)),('editor',lambda:setattr(ext,'isEditor',1)),('null query',lambda:setattr(ext,'query',None)),('missing interface',lambda:state.update(no_api=True)),('future interface',lambda:setattr(api,'version',2)),('invalid handle',lambda:state.update(handle=0xffffffff)),('missing branch API',lambda:setattr(api,'branch',None))]:
    ext.runtime=0x010B0F00;ext.isEditor=0;ext.query=ptr(query);api.version=1;api.branch=ptr(branch);state.update(no_api=False,handle=42)
    change();output=Registration(77,123,88);before=bytes(output)
    assert capture(C.byref(ext),C.byref(output))==0 and bytes(output)==before,name
    rows.append(name+' capture rejected without changing output')
ext.runtime=0x010B0F00;ext.isEditor=0;ext.query=ptr(query);api.version=1;api.branch=ptr(branch);state.update(no_api=False,handle=42)
for name,slot,thunk in [('branch allocation failure',None,base+0x2200000),('local allocation failure',base+0x2100000,None),('overlapping pools',base+0x2100000,base+0x2100000),('pool overlaps image',base+0x2100000,base+0x1000),('unreachable branch slot',0x700000000000,base+0x2200000)]:
    state.update(slot=slot,thunk=thunk);events.clear();output=Pools(123,456);before=bytes(output)
    assert acquire(C.byref(reg),base,size,signature,C.byref(output))==0 and bytes(output)==before,name
    assert not any(e[0]=='handle' for e in events)
    rows.append(name+' rejected with cached handle and unchanged output')
state.update(slot=base+0x2100000,thunk=base+0x2200000);signature[0]^=1;events.clear();output=Pools(123,456)
assert acquire(C.byref(reg),base,size,signature,C.byref(output))==0 and events==[]
rows.append('conflicting signature rejected before pool allocation')
cached=dll.CaptureCached;cached.argtypes=[C.POINTER(Extender),C.c_uint32,C.POINTER(Registration)];cached.restype=C.c_uint32
ext.pluginHandle=None;events.clear();output=Registration()
assert cached(C.byref(ext),91,C.byref(output))==1 and output.handle==91 and events==[('query',7)]
rows.append('production cached-handle capture never calls GetPluginHandle')
for name,change in [('invalid cached handle',lambda:None),('unsupported cached runtime',lambda:setattr(ext,'runtime',0x010B0DD0)),('cached editor',lambda:setattr(ext,'isEditor',1)),('cached null query',lambda:setattr(ext,'query',None)),('cached missing interface',lambda:state.update(no_api=True)),('cached future interface',lambda:setattr(api,'version',2)),('cached missing local API',lambda:setattr(api,'local',None))]:
    ext.runtime=0x010B0F00;ext.isEditor=0;ext.query=ptr(query);api.version=1;api.local=ptr(local);state.update(no_api=False)
    change();output=Registration(77,123,88);before=bytes(output);events.clear()
    assert cached(C.byref(ext),0xffffffff if name=='invalid cached handle' else 91,C.byref(output))==0 and bytes(output)==before,name
    assert not any(e[0]=='handle' for e in events)
    rows.append(name+' rejected with unchanged output')
report={'scope':'Compiled F4SE ABI/callback prototype tests with synthetic pool addresses. Not actual F4SE allocation or game validation. Capture must run during Load; never call GetPluginHandle later. Pool memory still requires real Windows validation before Commit. Failed F4SE allocations are not freed by the plugin.','cases':rows,'passed':len(rows),'dll_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'production_dll_changed':False}
(root.parents[1]/'research/laser-trampoline-test.json').write_text(json.dumps(report,indent=2))
print(json.dumps({'trampoline_abi_cases_passed':len(rows),'production_dll_changed':False}))
