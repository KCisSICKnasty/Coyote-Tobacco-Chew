import ctypes
import subprocess
from pathlib import Path

OP_APPLIED = 0
OP_ALREADY_CHANGED = 1
OP_SKIPPED_INVALID_PTR = 2
OP_SKIPPED_DISABLED = 3

MEM_COMMIT = 0x1000
MEM_RESERVE = 0x2000
MEM_RELEASE = 0x8000
PAGE_NOACCESS = 0x01
PAGE_READWRITE = 0x04

REPO_ROOT = Path(r"D:\Claude\coyote tobacco chew")
HARNESS_CPP = REPO_ROOT / "native" / "prototypes" / "test_batch3_ops_harness.cpp"
TEST_BUILD_DIR = REPO_ROOT / "build" / "test-harness"
TEST_DLL = TEST_BUILD_DIR / "test_batch3_ops.dll"
LLVM_BIN_CANDIDATES = [
    Path(r"F:\Claude\Sources\Tools\D root intake 2026-10-23\F4SE-Vibe\llvm\bin"),
    Path(r"F:\Claude\Sources\Tools\D root intake 2026-10-23\F4SE-Vibe\BethesdaGhidraScripts-git\tools\llvm\bin"),
]
LLVM_BIN = next((p for p in LLVM_BIN_CANDIDATES if (p / "clang-cl.exe").exists()), LLVM_BIN_CANDIDATES[0])


def compile_test_harness() -> Path:
    TEST_BUILD_DIR.mkdir(parents=True, exist_ok=True)
    clang_cl = LLVM_BIN / "clang-cl.exe"
    if not clang_cl.exists():
        clang_cl = Path("clang-cl")

    cmd = [
        str(clang_cl),
        "/nologo",
        "/LD",
        "/O2",
        "/W4",
        "/WX",
        "/std:c++20",
        "/GS-",
        "/EHa-",
        str(HARNESS_CPP),
        f"/Fe:{TEST_DLL}",
        f"/Fo:{TEST_BUILD_DIR / 'test_batch3_ops.obj'}",
        "/link",
        "/NOENTRY",
        "/NODEFAULTLIB",
        "kernel32.lib",
    ]
    subprocess.run(cmd, check=True)
    return TEST_DLL


def bind_exports(dll: ctypes.WinDLL) -> None:
    dll.TestNestedScalarU32.argtypes = [
        ctypes.c_void_p,
        ctypes.c_uint32,
        ctypes.c_uint32,
        ctypes.c_uint32,
        ctypes.c_uint32,
    ]
    dll.TestNestedScalarU32.restype = ctypes.c_uint8

    dll.TestNestedMaskedFlagU16.argtypes = [
        ctypes.c_void_p,
        ctypes.c_uint32,
        ctypes.c_uint32,
        ctypes.c_uint16,
        ctypes.c_uint16,
        ctypes.c_uint16,
    ]
    dll.TestNestedMaskedFlagU16.restype = ctypes.c_uint8

    dll.TestGuardedFloat.argtypes = [
        ctypes.c_void_p,
        ctypes.c_uint32,
        ctypes.c_float,
        ctypes.c_float,
        ctypes.c_float,
    ]
    dll.TestGuardedFloat.restype = ctypes.c_uint8


def run_batch3_op_tests() -> int:
    dll_path = compile_test_harness()
    dll = ctypes.WinDLL(str(dll_path))
    bind_exports(dll)

    kernel32 = ctypes.windll.kernel32
    kernel32.VirtualAlloc.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_uint32, ctypes.c_uint32]
    kernel32.VirtualAlloc.restype = ctypes.c_void_p
    kernel32.VirtualFree.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_uint32]
    kernel32.VirtualFree.restype = ctypes.c_bool

    form_buf = ctypes.create_string_buffer(0x200)
    sub_buf = ctypes.create_string_buffer(0x100)
    form_addr = ctypes.addressof(form_buf)
    sub_addr = ctypes.addressof(sub_buf)

    ctypes.c_uint64.from_address(form_addr + 0x40).value = sub_addr
    ctypes.c_uint32.from_address(sub_addr + 0x18).value = 0x00000010

    rc = dll.TestNestedScalarU32(form_addr, 0x40, 0x18, 0x00000010, 0x00000025)
    assert rc == OP_APPLIED
    assert ctypes.c_uint32.from_address(sub_addr + 0x18).value == 0x00000025

    rc = dll.TestNestedScalarU32(form_addr, 0x40, 0x18, 0x00000010, 0x00000099)
    assert rc == OP_ALREADY_CHANGED
    assert ctypes.c_uint32.from_address(sub_addr + 0x18).value == 0x00000025

    ctypes.c_uint16.from_address(sub_addr + 0x20).value = 0b1010_0000_0000_0101
    rc = dll.TestNestedMaskedFlagU16(
        form_addr,
        0x40,
        0x20,
        0b0000_0000_0000_1111,
        0b0000_0000_0000_0101,
        0b0000_0000_0000_1001,
    )
    assert rc == OP_APPLIED
    assert ctypes.c_uint16.from_address(sub_addr + 0x20).value == 0b1010_0000_0000_1001

    rc = dll.TestNestedMaskedFlagU16(
        form_addr,
        0x40,
        0x20,
        0b0000_0000_0000_1111,
        0b0000_0000_0000_0101,
        0b0000_0000_0000_0011,
    )
    assert rc == OP_ALREADY_CHANGED
    assert ctypes.c_uint16.from_address(sub_addr + 0x20).value == 0b1010_0000_0000_1001

    ctypes.c_uint64.from_address(form_addr + 0x48).value = 0
    rc = dll.TestNestedScalarU32(form_addr, 0x48, 0x10, 1, 2)
    assert rc == OP_SKIPPED_INVALID_PTR

    ctypes.c_uint64.from_address(form_addr + 0x50).value = 0x1234
    rc = dll.TestNestedScalarU32(form_addr, 0x50, 0x10, 1, 2)
    assert rc == OP_SKIPPED_INVALID_PTR

    reserved_page = kernel32.VirtualAlloc(None, 0x1000, MEM_RESERVE, PAGE_READWRITE)
    assert reserved_page is not None
    try:
        ctypes.c_uint64.from_address(form_addr + 0x58).value = reserved_page
        rc = dll.TestNestedScalarU32(form_addr, 0x58, 0x04, 1, 2)
        assert rc == OP_SKIPPED_INVALID_PTR
    finally:
        kernel32.VirtualFree(reserved_page, 0, MEM_RELEASE)

    noaccess_page = kernel32.VirtualAlloc(None, 0x1000, MEM_COMMIT | MEM_RESERVE, PAGE_NOACCESS)
    assert noaccess_page is not None
    try:
        ctypes.c_uint64.from_address(form_addr + 0x60).value = noaccess_page
        rc = dll.TestNestedMaskedFlagU16(form_addr, 0x60, 0x04, 0x00FF, 0x0001, 0x0002)
        assert rc == OP_SKIPPED_INVALID_PTR
    finally:
        kernel32.VirtualFree(noaccess_page, 0, MEM_RELEASE)

    rc = dll.TestNestedScalarU32(0, 0x40, 0x18, 1, 2)
    assert rc == OP_SKIPPED_INVALID_PTR

    ctypes.c_float.from_address(form_addr + 0x80).value = 1.2500002
    rc = dll.TestGuardedFloat(form_addr, 0x80, 1.25, 2.50, 1e-6)
    assert rc == OP_APPLIED
    assert abs(ctypes.c_float.from_address(form_addr + 0x80).value - 2.50) < 1e-6

    rc = dll.TestGuardedFloat(form_addr, 0x80, 1.25, 3.75, 1e-6)
    assert rc == OP_ALREADY_CHANGED
    assert abs(ctypes.c_float.from_address(form_addr + 0x80).value - 2.50) < 1e-6

    return 11


if __name__ == "__main__":
    passed = run_batch3_op_tests()
    print(f"Batch 3 synthetic memory cases passed: {passed}")
