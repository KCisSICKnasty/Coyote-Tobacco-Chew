#pragma once
#include "../minimal/abi.h"
namespace CoyoteLaser {
bool ValidateMemory(const void* pointer,U64 bytes,U32 kind,const void* imageBase) {
    const U64 address=reinterpret_cast<U64>(pointer);
    if (!address || !bytes || bytes>~U64(0)-address || kind>1 || (kind==0 && !imageBase)) return false;
    MemoryRegion region{};
    if (VirtualQuery(pointer,&region,sizeof(region))!=sizeof(region) || region.state!=0x1000 ||
        (region.protection&0x101) || !region.base || region.size<bytes) return false;
    const U64 start=reinterpret_cast<U64>(region.base);
    if (address<start || address-start>region.size-bytes) return false;
    const U32 access=region.protection&0xFF;
    if (kind==0) return region.type==0x1000000 && region.allocationBase==imageBase &&
        (access==0x20 || access==0x40 || access==0x80);
    return region.type==0x20000 && access==0x40;
}
}
