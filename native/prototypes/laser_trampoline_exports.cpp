#include "laser_trampoline.h"
extern "C" __declspec(dllexport) U32 Capture(const Extender* extender,CoyoteLaser::Registration* output) {
    return CoyoteLaser::CaptureDuringLoad(extender,output)?1:0;
}
extern "C" __declspec(dllexport) U32 Acquire(const CoyoteLaser::Registration* registration,U64 base,U64 imageSize,const U8* bytes,CoyoteLaser::Pools* output) {
    return CoyoteLaser::AcquirePools(registration,base,imageSize,bytes,output)?1:0;
}
extern "C" __declspec(dllexport) U32 CaptureCached(const Extender* extender,U32 handle,CoyoteLaser::Registration* output) {
    return CoyoteLaser::CaptureWithCachedHandleDuringLoad(extender,handle,output)?1:0;
}
