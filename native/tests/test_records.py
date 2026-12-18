import ctypes
import json
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LLVM = Path('F:/Claude/Sources/Tools/D root intake 2026-10-23/F4SE-Vibe/BethesdaGhidraScripts-git/tools/llvm/bin')
OUT = ROOT / 'build/ae240-development'
subprocess.run([str(LLVM / 'clang-cl.exe'), '/nologo', '/c', '/std:c++20', '/W4', '/WX', '/O2', '/GS-', '/GR-', '/Zl', '/clang:-ffreestanding', '/clang:-fno-builtin', str(ROOT / 'tests/record_exports.cpp'), '/Fo' + str(OUT / 'record-tests.obj')], check=True)
subprocess.run([str(LLVM / 'lld-link.exe'), '/dll', '/noentry', '/nodefaultlib', '/machine:x64', '/out:' + str(OUT / 'record-tests.dll'), str(OUT / 'record-tests.obj')], check=True)
lib = ctypes.CDLL(str(OUT / 'record-tests.dll'))


class Op(ctypes.Structure):
    _fields_ = [('group', ctypes.c_uint16), ('plugin', ctypes.c_uint8), ('formType', ctypes.c_uint8), ('local', ctypes.c_uint32), ('op', ctypes.c_uint8), ('size', ctypes.c_uint8), ('offset', ctypes.c_uint16), ('expect', ctypes.c_uint64), ('value', ctypes.c_uint64), ('expectPlugin', ctypes.c_uint8), ('valuePlugin', ctypes.c_uint8), ('level', ctypes.c_uint16), ('count', ctypes.c_int64)]


GETFORM = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_uint32)
lib.CoyoteTestApply.argtypes = [GETFORM, ctypes.POINTER(ctypes.c_uint32), ctypes.POINTER(ctypes.c_uint8), ctypes.POINTER(Op), ctypes.c_void_p]
lib.CoyoteTestApply.restype = ctypes.c_int
lib.CoyoteTestPluginBase.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.POINTER(ctypes.c_uint32)]
lib.CoyoteTestPluginBase.restype = ctypes.c_int
lib.CoyoteTestCounts.restype = ctypes.c_uint64
APPLIED, ALREADY, MISSING = 0, 1, 2
keep = []
forms = {}


def buf(size):
    b = ctypes.create_string_buffer(size)
    keep.append(b)
    return b


def addr(b):
    return ctypes.addressof(b)


def make_form(fid):
    b = buf(0x300)
    forms[fid] = addr(b)
    return b


@GETFORM
def get_form(fid):
    return forms.get(fid, 0)


bases = (ctypes.c_uint32 * 7)(0x00000000, 0x01000000, 0x02000000, 0x03000000, 0x04000000, 0x05000000, 0x06000000)
loaded = (ctypes.c_uint8 * 7)(1, 0, 0, 1, 0, 0, 1)
results = []


def run(op, form):
    return lib.CoyoteTestApply(get_form, bases, loaded, ctypes.byref(op), addr(form))


def check(name, cond):
    results.append(name)
    if not cond:
        print('FAIL', name)
        sys.exit(1)


f = make_form(0x000100)
struct.pack_into('<I', f, 0x30, 0)
op = Op(op=1, size=4, offset=0x30, expect=0, value=0x3F800000, expectPlugin=0xFF, valuePlugin=0xFF)
check('scalar applies on vanilla value', run(op, f) == APPLIED and struct.unpack_from('<I', f, 0x30)[0] == 0x3F800000)
check('scalar second pass is already', run(op, f) == ALREADY)
struct.pack_into('<I', f, 0x30, 0x40000000)
check('scalar leaves foreign value alone', run(op, f) == ALREADY and struct.unpack_from('<I', f, 0x30)[0] == 0x40000000)

target = make_form(0x1B272A)
f = make_form(0x000200)
struct.pack_into('<Q', f, 0x70, forms[0x1B272A])
op = Op(op=2, size=8, offset=0x70, expect=0x1B272A, value=0, expectPlugin=0, valuePlugin=0xFF)
check('form pointer cleared when it is the vanilla form', run(op, f) == APPLIED and struct.unpack_from('<Q', f, 0x70)[0] == 0)
check('form pointer already null', run(op, f) == ALREADY)

for fid in (0x18E3F7, 0x048856, 0x00EA36, 0x08158D):
    make_form(fid)
make_form(0x0300EA36)
make_form(0x03048856)
entries = buf(0x18 * 4)
for i, (fid, level, count) in enumerate([(0x18E3F7, 1, 1), (0x03048856, 1, 1), (0x08158D, 1, 1), (0x18E3F7, 5, 1)]):
    struct.pack_into('<QQHH', entries, i * 0x18, forms[fid], 0, count, level)
f = make_form(0x05430C)
struct.pack_into('<Q', f, 0x68 + 0x18, addr(entries))
struct.pack_into('<B', f, 0x68 + 0x29, 4)
rep = Op(op=3, offset=0x68, expect=0x18E3F7, expectPlugin=0, value=0x00EA36, valuePlugin=3, level=1, count=1)
check('leveled replace swaps matching level/count entry only', run(rep, f) == APPLIED and struct.unpack_from('<Q', entries, 0)[0] == forms[0x0300EA36] and struct.unpack_from('<Q', entries, 3 * 0x18)[0] == forms[0x18E3F7])
check('leveled replace second pass already', run(rep, f) == ALREADY)
rem = Op(op=4, offset=0x68, expect=0x048856, expectPlugin=3, valuePlugin=0xFF, level=1, count=1)
check('leveled remove shifts and shrinks', run(rem, f) == APPLIED and struct.unpack_from('<B', f, 0x68 + 0x29)[0] == 3 and struct.unpack_from('<Q', entries, 0x18)[0] == forms[0x08158D] and struct.unpack_from('<Q', entries, 3 * 0x18)[0] == 0)
check('leveled remove second pass already', run(rem, f) == ALREADY and struct.unpack_from('<B', f, 0x68 + 0x29)[0] == 3)

loaded[3] = 0
check('missing DLC plugin reports missing', run(Op(op=3, offset=0x68, expect=0x18E3F7, expectPlugin=0, value=0x00EA36, valuePlugin=3, level=5, count=1), f) == MISSING)
loaded[3] = 1

make_form(0x0AF0E4)
make_form(0x0AF0E2)
items = buf(8 * 3)
for i, fid in enumerate((0x07BB15, 0x0AF0E4, 0x07BB16)):
    struct.pack_into('<Q', items, i * 8, forms.get(fid, 0x1000 + i))
f = make_form(0x1A7FF4)
struct.pack_into('<QQI', f, 0x20, addr(items), 3, 3)
arr = Op(op=5, offset=0x20, expect=0x0AF0E4, expectPlugin=0, value=0x0AF0E2, valuePlugin=0)
check('outfit array element replaced', run(arr, f) == APPLIED and struct.unpack_from('<Q', items, 8)[0] == forms[0x0AF0E2])
check('outfit array second pass already', run(arr, f) == ALREADY)

make_form(0x2074AE)
make_form(0x09C2B8)
obj = buf(0x18)
struct.pack_into('<iiQQ', obj, 0, 2, 0, forms[0x2074AE], 0)
ptrs = buf(8)
struct.pack_into('<Q', ptrs, 0, addr(obj))
f = make_form(0x197545)
struct.pack_into('<QQI', f, 0x68, 0, addr(ptrs), 1)
check('container replace refuses count mismatch', run(Op(op=6, offset=0x68, expect=0x2074AE, expectPlugin=0, value=0x09C2B8, valuePlugin=0, count=1), f) == ALREADY)
check('container replace applies on matching count', run(Op(op=6, offset=0x68, expect=0x2074AE, expectPlugin=0, value=0x09C2B8, valuePlugin=0, count=2), f) == APPLIED and struct.unpack_from('<Q', obj, 8)[0] == forms[0x09C2B8])

handler = buf(0x1100)
files = []
for name, idx, small in ((b'Fallout4.esm', 0, 0), (b'DLCCoast.esm', 3, 0)):
    fb = buf(0x400)
    struct.pack_into('%ds' % len(name), fb, 0x70, name)
    struct.pack_into('<B', fb, 0x370, idx)
    files.append(addr(fb))
light = buf(0x400)
struct.pack_into('9s', light, 0x70, b'ccbgs.esl')
struct.pack_into('<H', light, 0x372, 0x12)
arrf = buf(16)
struct.pack_into('<QQ', arrf, 0, *files)
arrl = buf(8)
struct.pack_into('<Q', arrl, 0, addr(light))
struct.pack_into('<QQI', handler, 0xFC0, addr(arrf), 2, 2)
struct.pack_into('<QQI', handler, 0xFD8, addr(arrl), 1, 1)
o = ctypes.c_uint32()
check('plugin base resolves full plugin case-insensitively', lib.CoyoteTestPluginBase(addr(handler), b'dlccoast.ESM', ctypes.byref(o)) == 1 and o.value == 0x03000000)
check('plugin base resolves light plugin', lib.CoyoteTestPluginBase(addr(handler), b'CCBGS.esl', ctypes.byref(o)) == 1 and o.value == 0xFE012000)
check('absent plugin not resolved', lib.CoyoteTestPluginBase(addr(handler), b'DLCNukaWorld.esm', ctypes.byref(o)) == 0)
f = make_form(0x0E942B)
struct.pack_into('<I', f, 0x2A8, 0x00000043)
flags = Op(op=7, size=4, offset=0x2A8, expect=1, value=0, count=1, expectPlugin=0xFF, valuePlugin=0xFF)
check('flag op clears only the masked bit', run(flags, f) == APPLIED and struct.unpack_from('<I', f, 0x2A8)[0] == 0x42)
check('flag op second pass already', run(flags, f) == ALREADY)
struct.pack_into('<H', f, 0x7E, 0x1CB7)
tmpl = Op(op=7, size=2, offset=0x7E, expect=2, value=0, count=2, expectPlugin=0xFF, valuePlugin=0xFF)
check('16-bit flag op leaves neighbours intact', run(tmpl, f) == APPLIED and struct.unpack_from('<H', f, 0x7E)[0] == 0x1CB5)

make_form(0x00021FE7)
make_form(0x0001F827)
ipct = make_form(0x000E92B1)
struct.pack_into('<Q', ipct, 0x68, forms[0x00021FE7])
ipct_dnam = Op(op=2, size=8, offset=0x68, expect=0x00021FE7, expectPlugin=0, value=0x0001F827, valuePlugin=0)
check('batch3 ipct 000E92B1 dnam applies on vanilla', run(ipct_dnam, ipct) == APPLIED and struct.unpack_from('<Q', ipct, 0x68)[0] == forms[0x0001F827])
check('batch3 ipct 000E92B1 dnam second pass already', run(ipct_dnam, ipct) == ALREADY and struct.unpack_from('<Q', ipct, 0x68)[0] == forms[0x0001F827])
struct.pack_into('<Q', ipct, 0x68, forms[0x0001B272A])
check('batch3 ipct 000E92B1 dnam leaves foreign value alone', run(ipct_dnam, ipct) == ALREADY and struct.unpack_from('<Q', ipct, 0x68)[0] == forms[0x0001B272A])

wr = make_form(0x000EECC0)
struct.pack_into('<B', wr, 0x5B, 0x00)
wr_playable = Op(op=1, size=1, offset=0x5B, expect=0x00, value=0x01, expectPlugin=0xFF, valuePlugin=0xFF)
check('batch3 perk 000EECC0 playable applies on vanilla', run(wr_playable, wr) == APPLIED and struct.unpack_from('<B', wr, 0x5B)[0] == 0x01)
check('batch3 perk 000EECC0 playable second pass already', run(wr_playable, wr) == ALREADY and struct.unpack_from('<B', wr, 0x5B)[0] == 0x01)
struct.pack_into('<B', wr, 0x5B, 0x02)
check('batch3 perk 000EECC0 playable leaves foreign value alone', run(wr_playable, wr) == ALREADY and struct.unpack_from('<B', wr, 0x5B)[0] == 0x02)

SINGLETON = ctypes.CFUNCTYPE(ctypes.c_void_p)
ALLOCATE = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint64, ctypes.c_uint32, ctypes.c_bool)
manager = buf(16)
allocations = []


@SINGLETON
def singleton():
    return addr(manager)


@ALLOCATE
def allocate(mgr, size, align, required):
    allocations.append((mgr, size))
    return addr(buf(size))


lib.CoyoteTestApplyAlloc.argtypes = [GETFORM, SINGLETON, ALLOCATE, ctypes.POINTER(ctypes.c_uint32), ctypes.POINTER(ctypes.c_uint8), ctypes.POINTER(Op), ctypes.c_void_p]
lib.CoyoteTestApplyAlloc.restype = ctypes.c_int
make_form(0x09C2B7)
joe = make_form(0x197546)
append = Op(op=9, offset=0x68, value=0x09C2B7, valuePlugin=0, expectPlugin=0xFF, count=1)
check('append to empty container allocates through the game manager', lib.CoyoteTestApplyAlloc(get_form, singleton, allocate, bases, loaded, ctypes.byref(append), addr(joe)) == APPLIED and struct.unpack_from('<I', joe, 0x78)[0] == 1 and all(a[0] == addr(manager) for a in allocations))
arr_ptr = struct.unpack_from('<Q', joe, 0x70)[0]
entry_ptr = ctypes.c_uint64.from_address(arr_ptr).value
check('appended entry holds form and count', ctypes.c_int32.from_address(entry_ptr).value == 1 and ctypes.c_uint64.from_address(entry_ptr + 8).value == forms[0x09C2B7])
check('append second pass already', lib.CoyoteTestApplyAlloc(get_form, singleton, allocate, bases, loaded, ctypes.byref(append), addr(joe)) == ALREADY and struct.unpack_from('<I', joe, 0x78)[0] == 1)
check('append without allocator reports missing', run(Op(op=9, offset=0x68, value=0x0AF0E2, valuePlugin=0, expectPlugin=0xFF, count=1), joe) == MISSING)
sys.path.insert(0, str(ROOT / 'tools'))
import addrlib
lib.CoyoteTestResolve.argtypes = [ctypes.c_void_p, ctypes.c_uint64, ctypes.c_uint32, ctypes.c_int, ctypes.c_uint64, ctypes.POINTER(ctypes.c_uint64)]
lib.CoyoteTestResolve.restype = ctypes.c_int
rd_bytes = Path('D:/SICKnasty Suite/mods/Runtime Database/F4SE/Plugins/f4rd-runtime.bin').read_bytes()
rd = ctypes.create_string_buffer(rd_bytes, len(rd_bytes))
rva = ctypes.c_uint64()
expect = {0x010A0A30: ('1.10.163', 796114, 711558), 0x010A3D80: ('1.10.984', 2193092, 2688883), 0x010B0DD0: ('1.11.221', 2193092, 4796135), 0x010B0F00: ('1.11.240', 2193092, 4796135)}
for packed, (rt, form_id, handler_id) in expect.items():
    for which, ident in ((0, form_id), (1, handler_id)):
        ok = lib.CoyoteTestResolve(rd, len(rd_bytes), packed, which, 0x7FFFFFFF, ctypes.byref(rva))
        check('runtime database %s symbol %d matches address library' % (rt, which), ok == 1 and rva.value == addrlib.resolve(rt, ident))
check('unknown future runtime is refused', lib.CoyoteTestResolve(rd, len(rd_bytes), 0x010B1000, 0, 0x7FFFFFFF, ctypes.byref(rva)) == 0)
check('address beyond the executable image is refused', lib.CoyoteTestResolve(rd, len(rd_bytes), 0x010B0F00, 0, 0x1000, ctypes.byref(rva)) == 0)
bad = ctypes.create_string_buffer(rd_bytes[:4096], 4096)
check('truncated database rejected', lib.CoyoteTestResolve(bad, 4096, 0x010B0F00, 0, 0x7FFFFFFF, ctypes.byref(rva)) == -1)
counts = lib.CoyoteTestCounts()
plan = json.loads((ROOT / 'build/record-fixes-plan.json').read_text())
check('compiled table matches generated plan', (counts >> 32) == len(plan['ops']) and (counts & 0xFFFFFFFF) == len(plan['groups']))
report = {'status': 'passed', 'record_engine_cases': len(results), 'cases': results, 'compiled_ops': counts >> 32, 'game_tested': False}
(OUT / 'record-test-results.json').write_text(json.dumps(report, indent=1))
print(json.dumps(report))
