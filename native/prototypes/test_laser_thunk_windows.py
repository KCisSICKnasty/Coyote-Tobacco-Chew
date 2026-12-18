import ctypes
import hashlib
import json
import random
import struct
from pathlib import Path

root = Path(__file__).resolve().parents[2]
kernel = ctypes.WinDLL('kernel32', use_last_error=True)
kernel.VirtualAlloc.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_uint32, ctypes.c_uint32]
kernel.VirtualAlloc.restype = ctypes.c_void_p
kernel.VirtualProtect.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint32)]
kernel.VirtualProtect.restype = ctypes.c_int
kernel.FlushInstructionCache.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t]
kernel.FlushInstructionCache.restype = ctypes.c_int
kernel.GetCurrentProcess.restype = ctypes.c_void_p
kernel.VirtualFree.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_uint32]
kernel.VirtualFree.restype = ctypes.c_int
page = kernel.VirtualAlloc(None, 4096, 0x3000, 4)
if not page:
    raise ctypes.WinError(ctypes.get_last_error())
try:
    thunk_offset = 128
    return_offset = 192
    thunk = bytes.fromhex('8b5424588995e80000008995d8000000ba00000000ff2500000000') + struct.pack('<Q',page + return_offset)
    wrapper = bytes.fromhex('554889cd4883ec60895424509c588985f800000048b8') + struct.pack('<Q',page + thunk_offset) + bytes.fromhex('ffd09c588985fc0000008bc24883c4605dc3')
    if len(wrapper) >= thunk_offset or len(thunk) != 35:
        raise ValueError('Unexpected thunk layout')
    ctypes.memmove(page,wrapper,len(wrapper))
    ctypes.memmove(page+thunk_offset,thunk,len(thunk))
    ctypes.memmove(page+return_offset,b'\xc3',1)
    previous = ctypes.c_uint32()
    if not kernel.VirtualProtect(page,4096,0x20,ctypes.byref(previous)):
        raise ctypes.WinError(ctypes.get_last_error())
    if not kernel.FlushInstructionCache(kernel.GetCurrentProcess(),page,4096):
        raise ctypes.WinError(ctypes.get_last_error())
    function = ctypes.CFUNCTYPE(ctypes.c_uint32,ctypes.c_void_p,ctypes.c_uint32)(page)
    rng = random.Random(87257)
    cases = [0,1,2,5,6,255,256,65535,65536,0x7FFFFFFF,0x80000000,0xFFFFFFFF] + [rng.getrandbits(32) for _ in range(4096)]
    for ammo in cases:
        context = ctypes.create_string_buffer(bytes([0xA5])*512,512)
        result = function(context,ammo)
        actual = context.raw
        if result != 0 or struct.unpack_from('<I',actual,0xD8)[0] != ammo or struct.unpack_from('<I',actual,0xE8)[0] != ammo:
            raise ValueError('Thunk output mismatch')
        if actual[0xF8:0xFC] != actual[0xFC:0x100]:
            raise ValueError('Thunk changed EFLAGS')
        allowed = set(range(0xD8,0xDC)) | set(range(0xE8,0xEC)) | set(range(0xF8,0x100))
        if any(value != 0xA5 for i,value in enumerate(actual) if i not in allowed):
            raise ValueError('Out-of-scope memory write')
    report = {'status':'passed','synthetic_cases':len(cases),'thunk_bytes':len(thunk),'thunk_prefix_sha256':hashlib.sha256(thunk[:-8]).hexdigest(),'checks':['Two bounded synthetic frame fields receive supplied ammo','EDX is cleared','EFLAGS preserved','Absolute continuation reached','All other synthetic frame bytes preserved'],'scope':'Windows x64 synthetic thunk execution only. Not an F4SE plugin, not injected into Fallout 4, not a game test or full function/register liveness proof.','credit':'Original fix psydel; F4SE Team; Nukem9. Synthetic test kcissicknasty.','game_tested':False,'integrated':False}
    (root/'research/laser-thunk-test.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report))
finally:
    if not kernel.VirtualFree(page,0,0x8000):
        raise ctypes.WinError(ctypes.get_last_error())
