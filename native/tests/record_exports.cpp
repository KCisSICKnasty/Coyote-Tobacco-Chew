#define COYOTE_MOCK
#include "../minimal/records.h"
using namespace CoyoteRecords;
extern "C" __declspec(dllexport) int CoyoteTestApply(GetFormFn getForm, const U32* bases, const U8* loaded, const Op* op, U8* form) {
    Context c{};
    c.getForm = getForm;
    for (U32 i = 0; i < sizeof(plugins) / sizeof(plugins[0]); ++i) { c.base[i] = bases[i]; c.loaded[i] = loaded[i] != 0; }
    return static_cast<int>(Apply(c, *op, form));
}
extern "C" __declspec(dllexport) int CoyoteTestApplyAlloc(GetFormFn getForm, SingletonFn singleton, AllocateFn allocate, const U32* bases, const U8* loaded, const Op* op, U8* form) {
    Context c{};
    c.getForm = getForm;
    c.memorySingleton = singleton;
    c.memoryAllocate = allocate;
    for (U32 i = 0; i < sizeof(plugins) / sizeof(plugins[0]); ++i) { c.base[i] = bases[i]; c.loaded[i] = loaded[i] != 0; }
    return static_cast<int>(Apply(c, *op, form));
}
extern "C" __declspec(dllexport) int CoyoteTestPluginBase(U8* handler, const char* name, U32* out) {
    return PluginBase(handler, name, out) ? 1 : 0;
}
extern "C" __declspec(dllexport) int CoyoteTestResolve(const U8* data, U64 size, U32 runtime, int which, U64 imageSize, U64* rva) {
    CoyoteRdb::Database db{};
    if (!CoyoteRdb::Parse(data, size, &db)) return -1;
    return CoyoteRdb::Resolve(db, runtime, which ? dataHandlerSymbol : getFormSymbol, imageSize, rva) ? 1 : 0;
}
extern "C" __declspec(dllexport) U64 CoyoteTestCounts() {
    return (static_cast<U64>(sizeof(ops) / sizeof(ops[0])) << 32) | (sizeof(groups) / sizeof(groups[0]));
}
