#pragma once
#include "../minimal/abi.h"
namespace CoyoteLaser {
struct Plan { U8 thunk[35]; U8 branch[7]; U8 pointer[8]; };
constexpr U8 expected[32] = {
    0x33,0xC0,0x44,0x8B,0xE0,0xEB,0x1D,0x84,
    0xC0,0x75,0x06,0x38,0x44,0x24,0x40,0x74,
    0x13,0x44,0x8B,0xE2,0xB8,0,0,0,
    0,0x44,0x2B,0xA5,0xE8,0,0,0
};
inline U64 SiteRva(U32 runtime) {
    return runtime == 0x010B0F00 ? 0xCCE84D : runtime == 0x010B0DD0 ? 0xCCE4BD : runtime == 0x010A3D80 ? 0xC4887D : 0;
}
bool Build(U32 runtime, U64 base, U64 imageSize, const U8* bytes, U64 thunk, U64 slot, Plan* output) {
    const U64 rva = SiteRva(runtime);
    if (!rva || !base || !bytes || !output || !thunk || !slot ||
        imageSize < rva + 32 || base > ~U64(0) - imageSize ||
        thunk > ~U64(0) - 35 || slot > ~U64(0) - 8) return false;
    for (U32 i=0;i<32;++i) if (bytes[i] != expected[i]) return false;
    const U64 next = base + rva + 6;
    U32 displacement{};
    if (slot >= next) {
        if (slot - next > 0x7FFFFFFF) return false;
        displacement = static_cast<U32>(slot - next);
    } else {
        if (next - slot > 0x80000000) return false;
        displacement = U32(0) - static_cast<U32>(next - slot);
    }
    constexpr U8 code[27] = {
        0x8B,0x54,0x24,0x58,0x89,0x95,0xE8,0,0,0,
        0x89,0x95,0xD8,0,0,0,0xBA,0,0,0,0,
        0xFF,0x25,0,0,0,0
    };
    Plan plan{};
    for (U32 i=0;i<27;++i) plan.thunk[i]=code[i];
    const U64 continuation=base+rva+7;
    for (U32 i=0;i<8;++i) {
        plan.thunk[27+i]=static_cast<U8>(continuation>>(i*8));
        plan.pointer[i]=static_cast<U8>(thunk>>(i*8));
    }
    plan.branch[0]=0xFF;plan.branch[1]=0x25;plan.branch[6]=0x90;
    for (U32 i=0;i<4;++i) plan.branch[2+i]=static_cast<U8>(displacement>>(i*8));
    *output=plan;
    return true;
}
}
