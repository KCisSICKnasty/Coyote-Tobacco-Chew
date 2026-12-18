#include "laser_plan.h"
extern "C" __declspec(dllexport) bool CoyoteLaserPlan(U32 runtime, U64 base, U64 size, const U8* bytes, U64 thunk, U64 slot, CoyoteLaser::Plan* output) {
    return CoyoteLaser::Build(runtime,base,size,bytes,thunk,slot,output);
}
#include "laser_commit.h"
namespace LaserMock {
U8 image[0xCCE84D+64];
U8 thunk[35];
U8 slot[8];
U32 scenario;
U32 protects;
U32 flushes;
bool Validate(const void*,U64,U32 kind) { return !(scenario==1 || (scenario==2 && kind==1)); }
bool Protect(void*,U64,U32,U32* old) {
    ++protects;*old=0x20;
    if (scenario==4 && protects==1) return false;
    if (scenario==5 && protects==1) image[0xCCE84D+12]^=1;
    if (scenario==7 && protects==2) return false;
    if (scenario==8 && protects>=2) return false;
    return true;
}
bool Flush(const void*,U64) {
    ++flushes;
    return !((scenario==3 && flushes==1) || (scenario==6 && flushes==3));
}
}
extern "C" __declspec(dllexport) U32 CoyoteLaserCommitScenario(U32 scenario) {
    LaserMock::scenario=scenario;LaserMock::protects=LaserMock::flushes=0;
    auto* site=LaserMock::image+0xCCE84D;
    for (U32 i=0;i<32;++i) site[i]=CoyoteLaser::expected[i];
    if (scenario==9) site[31]^=1;
    CoyoteLaser::Operations operations{LaserMock::Validate,LaserMock::Protect,LaserMock::Flush};
    if (scenario==10) operations.flush=nullptr;
    U8* slot=scenario==11 ? LaserMock::thunk+8 : scenario==12 ? site+16 : LaserMock::slot;
    auto result=CoyoteLaser::Commit(scenario==13 ? 0x010B0DD0 : 0x010B0F00,reinterpret_cast<U64>(LaserMock::image),sizeof(LaserMock::image),LaserMock::thunk,slot,operations);
    const bool patched=site[0]==0xFF && site[1]==0x25 && site[6]==0x90;
    if (scenario!=5 && scenario!=9 && result!=CoyoteLaser::Applied && !CoyoteLaser::Signature(site)) return 0xFFFFFFFF;
    return result | (LaserMock::protects<<8) | (LaserMock::flushes<<16) | (static_cast<U32>(patched)<<24);
}
