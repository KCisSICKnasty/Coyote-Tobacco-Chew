import ctypes as C
import hashlib
import json
from pathlib import Path
root=Path(__file__).resolve().parent
path=root/'build/laser-memory-tests.dll'
dll=C.WinDLL(str(path));check=dll.CheckMemory
check.argtypes=[C.c_void_p,C.c_uint64,C.c_uint32,C.c_void_p];check.restype=C.c_uint32
kernel=C.WinDLL('kernel32',use_last_error=True)
alloc=kernel.VirtualAlloc;alloc.argtypes=[C.c_void_p,C.c_size_t,C.c_uint32,C.c_uint32];alloc.restype=C.c_void_p
protect=kernel.VirtualProtect;protect.argtypes=[C.c_void_p,C.c_size_t,C.c_uint32,C.POINTER(C.c_uint32)];protect.restype=C.c_int
free=kernel.VirtualFree;free.argtypes=[C.c_void_p,C.c_size_t,C.c_uint32];free.restype=C.c_int
base=alloc(None,8192,0x3000,0x40)
if not base:raise C.WinError(C.get_last_error())
rows=[]
def test(name,pointer,size,kind,image,expected):
    actual=check(pointer,size,kind,image)
    if actual!=expected:raise AssertionError((name,actual,expected))
    rows.append({'scenario':name,'passed':True})
def access(pointer,size,value):
    old=C.c_uint32()
    if not protect(pointer,size,value,C.byref(old)):raise C.WinError(C.get_last_error())
try:
    test('committed private RWX pool accepted',base,35,1,None,1)
    test('image gate rejects private RWX',base,32,0,base,0)
    test('null rejected',None,35,1,None,0)
    test('zero size rejected',base,0,1,None,0)
    test('overflow rejected',0xfffffffffffffff0,35,1,None,0)
    test('unknown kind rejected',base,35,2,None,0)
    test('missing image owner rejected',base,32,0,None,0)
    test('allocation overrun rejected',base+8190,35,1,None,0)
    access(base,4096,0x04);test('readwrite nonexecuting pool rejected',base,35,1,None,0)
    access(base,4096,0x02);test('readonly pool rejected',base,35,1,None,0)
    access(base,4096,0x01);test('noaccess pool rejected',base,35,1,None,0)
    access(base,4096,0x140);test('guard pool rejected without reading',base,35,1,None,0)
    access(base,4096,0x10);test('execute-only pool rejected',base,35,1,None,0)
    access(base,4096,0x40);access(base+4096,4096,0x04)
    test('cross-protection-boundary rejected',base+4080,35,1,None,0)
    test('exact last-byte region accepted',base+4095,1,1,None,1)
    address=C.cast(check,C.c_void_p).value
    test('owned executable image accepted',address,16,0,dll._handle,1)
    test('wrong executable image owner rejected',address,16,0,dll._handle+4096,0)
    test('image memory cannot be trampoline pool',address,16,1,None,0)
    if not free(base,4096,0x4000):raise C.WinError(C.get_last_error())
    test('decommitted pool rejected',base,35,1,None,0)
finally:
    if not free(base,0,0x8000):raise C.WinError(C.get_last_error())
report={'scope':'Actual Windows VirtualQuery and VirtualProtect page tests in isolated Python process; no game execution, no game memory writes, no F4SE allocator or production module integration.','dll_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'cases':rows,'passed':len(rows)}
(root.parents[1]/'research/laser-memory-test.json').write_text(json.dumps(report,indent=2))
print(json.dumps({'real_windows_memory_cases_passed':len(rows),'production_dll_changed':False}))
