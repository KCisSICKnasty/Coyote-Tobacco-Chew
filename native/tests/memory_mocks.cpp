#define COYOTE_MOCK
#include "../minimal/plugin.cpp"
namespace Mock {
U8 image[0xD10000];
U8 laserThunk[64];
U8 laserSlot[16];
bool laserTest;
bool qmlTest;
U32 allocations;
U32 scenario;
U32 protectCalls;
U32 flushCalls;
}
extern "C" {
Handle GetModuleHandleW(const wchar_t* name) {
    if (!name) return Mock::image;
    if (Mock::scenario == 2) return reinterpret_cast<Handle>(1);
    if (Mock::qmlTest && Mock::scenario == 7) return reinterpret_cast<Handle>(1);
    return nullptr;
}
int GetModuleHandleExW(U32, const wchar_t*, Handle* result) { *result = Mock::image; return 1; }
U32 GetModuleFileNameW(Handle, wchar_t*, U32) { return 0; }
bool WEq(const wchar_t* a, const wchar_t* b) { while (*a && *b) { if (*a != *b) return false; ++a; ++b; } return *a == *b; }
U32 GetPrivateProfileIntW(const wchar_t* section, const wchar_t* key, int def, const wchar_t*) {
    if (Mock::scenario == 1 && !Mock::qmlTest) return 0;
    if (Mock::qmlTest) {
        if (WEq(section, L"General") && WEq(key, L"Enabled")) return 1;
        if (WEq(section, L"Fixes") && WEq(key, L"QuestMarkerLimitFix")) return Mock::scenario == 2 ? 0 : 1;
        if (WEq(section, L"Fixes")) return 0;
        return static_cast<U32>(def);
    }
    return 1;
}
Handle GetCurrentProcess() { return reinterpret_cast<Handle>(static_cast<S64>(-1)); }
int K32GetModuleInformation(Handle, Handle, ModuleInfo* result, U32) {
    result->base = Mock::image;
    result->size = sizeof(Mock::image);
    if (Mock::qmlTest && Mock::scenario == 8) return 0;
    return (Mock::scenario == 3 && !Mock::qmlTest) ? 0 : 1;
}
U64 VirtualQuery(const void* pointer, MemoryRegion* result, U64) {
    if (Mock::laserTest && (pointer==Mock::laserThunk || pointer==Mock::laserSlot)) {
        result->base=const_cast<void*>(pointer);result->allocationBase=const_cast<void*>(pointer);
        result->size=pointer==Mock::laserThunk?64:16;result->state=0x1000;result->protection=0x40;
        result->type=Mock::scenario==16?0x1000000:0x20000;return sizeof(MemoryRegion);
    }
    result->base = Mock::image;
    result->allocationBase = Mock::image;
    result->size = sizeof(Mock::image);
    result->state = 0x1000;
    result->protection = 0x20;
    result->type = ((Mock::scenario == 4 && !Mock::qmlTest) || (Mock::qmlTest && Mock::scenario == 9)) ? 0x20000 : 0x1000000;
    if (Mock::scenario == 5 && !Mock::qmlTest) result->protection |= 0x100;
    if (Mock::scenario == 6 && !Mock::qmlTest) result->size = Coyote::waterRva + 5;
    return sizeof(MemoryRegion);
}
int VirtualProtect(void* addr, U64, U32, U32* old) {
    ++Mock::protectCalls;
    *old = 0x20;
    if (Mock::qmlTest) {
        auto off = static_cast<U8*>(addr) - Mock::image;
        if (Mock::scenario == 109 && Mock::protectCalls == 1) return 0;
        if (Mock::scenario == 110 && Mock::protectCalls == 2) return 0;
        if (Mock::scenario == 112 && Mock::protectCalls == 1) {
            Mock::image[off - 3 + 8] ^= 1;
        }
        return 1;
    }
    if (Mock::scenario == 9 && !Mock::qmlTest && Mock::protectCalls == 1) return 0;
    if (Mock::scenario == 10 && !Mock::qmlTest && Mock::protectCalls == 1) Mock::image[(Mock::laserTest?0xCCE84D:Coyote::waterRva) + 8] ^= 1;
    if (Mock::scenario == 12 && !Mock::qmlTest && Mock::protectCalls == 2) return 0;
    return 1;
}
int FlushInstructionCache(Handle, const void*, U64) {
    ++Mock::flushCalls;
    if (Mock::qmlTest && Mock::scenario == 113 && Mock::flushCalls == 1) return 0;
    return Mock::scenario == 11 ? 0 : 1;
}
Handle CreateFileW(const wchar_t*, U32, U32, void*, U32, U32, Handle) { return reinterpret_cast<Handle>(static_cast<S64>(-1)); }
int WriteFile(Handle, const void*, U32, U32*, void*) { return 0; }
int CloseHandle(Handle) { return 1; }
__declspec(dllexport) U32 CoyoteTestMemoryScenario(U32 scenario) {
    Mock::laserTest=false;
    Mock::scenario = scenario;
    Mock::protectCalls = Mock::flushCalls = 0;
    Coyote::runtime = scenario == 13 ? 0 : scenario >= 14 ? Coyote::runtime221 : Coyote::runtime240;
    const auto activeRva = scenario >= 14 ? Coyote::WaterRva(Coyote::runtime221) : Coyote::waterRva;
    Coyote::config[0] = L'x';
    for (U32 i = 0; i < 24; ++i) Mock::image[activeRva + i] = Coyote::original[i];
    if (scenario >= 14) for (U32 i = 0; i < 24; ++i) Mock::image[Coyote::waterRva + i] = Coyote::original[i];
    if (scenario == 15) Mock::image[activeRva + 8] ^= 1;
    if (scenario == 7) for (U32 i = 2; i < 6; ++i) Mock::image[Coyote::waterRva + i] = 0;
    if (scenario == 8) Mock::image[Coyote::waterRva] ^= 1;
    Coyote::WaterPickup();
    const auto state = Coyote::Classify(Mock::image + activeRva);
    if (scenario >= 14 && Coyote::Classify(Mock::image + Coyote::waterRva) != 1) return 0xFFFFFFFF;
    return static_cast<U32>(state) | (Mock::protectCalls << 8) | (Mock::flushCalls << 16);
}
}

namespace LaserMock {
void* Branch(U32 handle,U64 bytes) {
    if (handle!=42 || bytes!=8) return nullptr;
    ++Mock::allocations;
    if (Mock::scenario==18) return reinterpret_cast<void*>(0x700000000000);
    return Mock::laserSlot;
}
void* Local(U32 handle,U64 bytes) {
    if (handle!=42 || bytes!=35) return nullptr;
    ++Mock::allocations;
    return Mock::scenario==17?nullptr:Mock::laserThunk;
}
CoyoteLaser::TrampolineInterface api{1,Branch,Local};
}
extern "C" __declspec(dllexport) U32 CoyoteTestLaserScenario(U32 scenario) {
    Mock::laserTest=true;Mock::scenario=scenario;
    Mock::protectCalls=Mock::flushCalls=Mock::allocations=0;
    Coyote::runtime=scenario==13?Coyote::runtime221:Coyote::runtime240;
    Coyote::config[0]=L'x';Coyote::laserReady=scenario!=14;
    Coyote::laserRegistration={42,&LaserMock::api,Coyote::runtime240};
    for (U32 i=0;i<32;++i) Mock::image[0xCCE84D+i]=CoyoteLaser::expected[i];
    for (U32 i=0;i<64;++i) Mock::laserThunk[i]=0xA5;
    for (U32 i=0;i<16;++i) Mock::laserSlot[i]=0xA5;
    if (scenario==8) Mock::image[0xCCE84D]^=1;
    Coyote::LaserMusket();
    const U8* site=Mock::image+0xCCE84D;
    U32 state=CoyoteLaser::Signature(site)?0:site[0]==0xFF && site[1]==0x25 && site[6]==0x90?1:2;
    if (state==1) {
        U64 target=0,continuation=0;
        for (U32 i=0;i<8;++i) { target|=static_cast<U64>(Mock::laserSlot[i])<<(i*8);continuation|=static_cast<U64>(Mock::laserThunk[27+i])<<(i*8); }
        if (target!=reinterpret_cast<U64>(Mock::laserThunk) || continuation!=reinterpret_cast<U64>(site)+7) return 0xFFFFFFFF;
        for (U32 i=7;i<32;++i) if (site[i]!=CoyoteLaser::expected[i]) return 0xFFFFFFFF;
    }
    return state|(Mock::protectCalls<<8)|(Mock::flushCalls<<16)|(Mock::allocations<<24);
}
extern "C" __declspec(dllexport) U32 CoyoteTestQuestMarkerScenario(U32 scenario) {
    Mock::laserTest=false; Mock::qmlTest=true;
    Mock::scenario=scenario; Mock::protectCalls=Mock::flushCalls=Mock::allocations=0;
    Coyote::runtime = (scenario==1)?Coyote::runtime221 : (scenario==3)?0x010B0DD1u : Coyote::runtime240;
    Coyote::config[0]=L'x';
    const Coyote::QuestMarkerProfile* p=&Coyote::questMarkerProfiles[Coyote::runtime==Coyote::runtime221?0:1];
    for (U32 i=0;i<sizeof(Mock::image);++i) Mock::image[i]=0;
    for (U32 s=0;s<2;++s) for (U32 i=0;i<16;++i) Mock::image[p->sites[s].rva+i]=p->sites[s].expected[i];
    if (scenario==4) { for (U32 s=0;s<2;++s) Mock::image[p->sites[s].rva+3]=0x7F; }
    if (scenario==5) { Mock::image[p->sites[0].rva+8]^=1; }
    if (scenario==6) { Mock::image[p->sites[0].rva+3]=0x7F; }
    if (scenario==7) { /* GetModuleHandleW returns non-null for name? scenario 2 already did - use special */ }
    Coyote::QuestMarkerLimitFix();
    const int st = Coyote::QuestMarkerProfileClassify(Mock::image+p->sites[0].rva, Mock::image+p->sites[1].rva, *p);
    return static_cast<U32>(st) | (Mock::protectCalls<<8) | (Mock::flushCalls<<16);
}
