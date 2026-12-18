#pragma once
#include "laser_plan.h"
namespace CoyoteLaser {
struct TrampolineInterface {
    U32 version;
    void* (*branch)(U32,U64);
    void* (*local)(U32,U64);
};
struct Registration { U32 handle; TrampolineInterface* trampoline; U32 runtime; };
struct Pools { U8* thunk; U8* slot; };
static_assert(sizeof(TrampolineInterface)==24 && sizeof(Registration)==24 && sizeof(Pools)==16);
bool CaptureWithCachedHandleDuringLoad(const Extender* extender,U32 handle,Registration* output) {
    if (!extender || !output || extender->isEditor || !SiteRva(extender->runtime) ||
        !extender->query || handle==0xFFFFFFFF) return false;
    auto* api=static_cast<TrampolineInterface*>(extender->query(7));
    if (!api || api->version!=1 || !api->branch || !api->local) return false;
    *output={handle,api,extender->runtime};
    return true;
}
bool CaptureDuringLoad(const Extender* extender,Registration* output) {
    if (!extender || !output || extender->isEditor || !SiteRva(extender->runtime) ||
        !extender->query || !extender->pluginHandle) return false;
    auto* api=static_cast<TrampolineInterface*>(extender->query(7));
    if (!api || api->version!=1 || !api->branch || !api->local) return false;
    const auto handle=extender->pluginHandle();
    if (handle==0xFFFFFFFF) return false;
    *output={handle,api,extender->runtime};
    return true;
}
bool AcquirePools(const Registration* registration,U64 base,U64 imageSize,const U8* bytes,Pools* output) {
    if (!registration) return false;
    const U64 rva=SiteRva(registration->runtime);
    if (!rva || !output || registration->handle==0xFFFFFFFF ||
        !registration->trampoline || registration->trampoline->version!=1 ||
        !registration->trampoline->branch || !registration->trampoline->local || !bytes || !base ||
        imageSize<rva+32 || base>~U64(0)-imageSize) return false;
    for (U32 i=0;i<32;++i) if (bytes[i]!=expected[i]) return false;
    auto* slot=static_cast<U8*>(registration->trampoline->branch(registration->handle,8));
    if (!slot) return false;
    auto* thunk=static_cast<U8*>(registration->trampoline->local(registration->handle,35));
    if (!thunk) return false;
    const U64 t=reinterpret_cast<U64>(thunk),s=reinterpret_cast<U64>(slot);
    Plan plan{};
    if (!Build(registration->runtime,base,imageSize,bytes,t,s,&plan)) return false;
    if ((t<s+8 && s<t+35) || (t<base+imageSize && base<t+35) || (s<base+imageSize && base<s+8)) return false;
    *output={thunk,slot};
    return true;
}
}
