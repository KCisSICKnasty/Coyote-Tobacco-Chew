#pragma once
#include "laser_plan.h"
namespace CoyoteLaser {
struct Operations {
    bool (*validate)(const void*,U64,U32);
    bool (*protect)(void*,U64,U32,U32*);
    bool (*flush)(const void*,U64);
};
enum Result : U32 { Rejected, Applied, PoolFlushFailed, ProtectFailed, ChangedBeforeWrite, PatchFlushFailed, RestoreFailed };
bool Overlaps(U64 a,U64 an,U64 b,U64 bn) { return a < b+bn && b < a+an; }
bool Signature(const U8* site) {
    for (U32 i=0;i<32;++i) if (site[i]!=expected[i]) return false;
    return true;
}
Result Commit(U32 runtime,U64 base,U64 imageSize,U8* thunk,U8* slot,const Operations& operations) {
    const U64 rva=SiteRva(runtime);
    if (!rva || !operations.validate || !operations.protect || !operations.flush || !base ||
        imageSize<rva+32 || base>~U64(0)-imageSize ||
        !thunk || !slot || reinterpret_cast<U64>(thunk)>~U64(0)-35 || reinterpret_cast<U64>(slot)>~U64(0)-8) return Rejected;
    auto* site=reinterpret_cast<U8*>(base+rva);
    if (Overlaps(reinterpret_cast<U64>(thunk),35,reinterpret_cast<U64>(slot),8) ||
        Overlaps(base,imageSize,reinterpret_cast<U64>(thunk),35) ||
        Overlaps(base,imageSize,reinterpret_cast<U64>(slot),8) ||
        !operations.validate(site,32,0) || !operations.validate(thunk,35,1) || !operations.validate(slot,8,1)) return Rejected;
    Plan plan{};
    if (!Build(runtime,base,imageSize,site,reinterpret_cast<U64>(thunk),reinterpret_cast<U64>(slot),&plan)) return Rejected;
    for (U32 i=0;i<35;++i) thunk[i]=plan.thunk[i];
    for (U32 i=0;i<8;++i) slot[i]=plan.pointer[i];
    if (!operations.flush(thunk,35) || !operations.flush(slot,8)) return PoolFlushFailed;
    U32 old{};
    if (!operations.protect(site,7,0x40,&old)) return ProtectFailed;
    if (!Signature(site)) {
        U32 ignored{};
        if (!operations.protect(site,7,old,&ignored)) return RestoreFailed;
        return ChangedBeforeWrite;
    }
    auto* destination=reinterpret_cast<volatile U8*>(site);
    for (U32 i=0;i<7;++i) destination[i]=plan.branch[i];
    if (!operations.flush(site,7)) {
        for (U32 i=0;i<7;++i) destination[i]=expected[i];
        operations.flush(site,7);
        U32 ignored{};
        if (!operations.protect(site,7,old,&ignored)) return RestoreFailed;
        return PatchFlushFailed;
    }
    U32 ignored{};
    if (!operations.protect(site,7,old,&ignored)) {
        for (U32 i=0;i<7;++i) destination[i]=expected[i];
        operations.flush(site,7);
        operations.protect(site,7,old,&ignored);
        return RestoreFailed;
    }
    return Applied;
}
}
