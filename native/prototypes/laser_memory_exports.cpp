#include "laser_memory.h"
extern "C" __declspec(dllexport) U32 CheckMemory(const void* pointer,U64 bytes,U32 kind,const void* imageBase) {
    return CoyoteLaser::ValidateMemory(pointer,bytes,kind,imageBase)?1:0;
}
