#pragma once
using U8 = unsigned char;
using U16 = unsigned short;
using U32 = unsigned int;
using U64 = unsigned long long;
using S64 = long long;
using Handle = void*;
static_assert(sizeof(void*) == 8 && sizeof(U32) == 4 && sizeof(wchar_t) == 2);
struct MemoryRegion {
    void* base;
    void* allocationBase;
    U32 allocationProtection;
    U16 partition;
    U16 padding;
    U64 size;
    U32 state;
    U32 protection;
    U32 type;
    U32 tail;
};
struct ModuleInfo { void* base; U32 size; U32 padding; void* entry; };
static_assert(sizeof(MemoryRegion) == 48 && sizeof(ModuleInfo) == 24);
#ifdef COYOTE_MOCK
#define COYOTE_IMPORT
#else
#define COYOTE_IMPORT __declspec(dllimport)
#endif
extern "C" {
COYOTE_IMPORT Handle GetModuleHandleW(const wchar_t*);
COYOTE_IMPORT int GetModuleHandleExW(U32, const wchar_t*, Handle*);
COYOTE_IMPORT U32 GetModuleFileNameW(Handle, wchar_t*, U32);
COYOTE_IMPORT U32 GetPrivateProfileIntW(const wchar_t*, const wchar_t*, int, const wchar_t*);
COYOTE_IMPORT Handle GetCurrentProcess();
COYOTE_IMPORT int K32GetModuleInformation(Handle, Handle, ModuleInfo*, U32);
COYOTE_IMPORT U64 VirtualQuery(const void*, MemoryRegion*, U64);
COYOTE_IMPORT int VirtualProtect(void*, U64, U32, U32*);
COYOTE_IMPORT int FlushInstructionCache(Handle, const void*, U64);
COYOTE_IMPORT Handle CreateFileW(const wchar_t*, U32, U32, void*, U32, U32, Handle);
COYOTE_IMPORT int WriteFile(Handle, const void*, U32, U32*, void*);
COYOTE_IMPORT int CloseHandle(Handle);
COYOTE_IMPORT int GetFileSizeEx(Handle, S64*);
COYOTE_IMPORT Handle CreateFileMappingW(Handle, void*, U32, U32, U32, const wchar_t*);
COYOTE_IMPORT void* MapViewOfFile(Handle, U32, U32, U32, U64);
COYOTE_IMPORT int UnmapViewOfFile(const void*);
}
struct PluginInfo { U32 infoVersion; const char* name; U32 version; };
struct Extender {
    U32 version;
    U32 runtime;
    U32 editorVersion;
    U32 isEditor;
    void* (*query)(U32);
    U32 (*pluginHandle)();
    U32 (*releaseIndex)();
    const PluginInfo* (*pluginInfo)(const char*);
};
struct Message { const char* sender; U32 type; U32 length; void* data; };
struct Messaging {
    U32 version;
    bool (*listen)(U32, const char*, void (*)(Message*));
    bool (*dispatch)(U32, U32, void*, U32, const char*);
    void* (*eventDispatcher)(U32);
};
struct VersionData {
    U32 dataVersion;
    U32 pluginVersion;
    char name[256];
    char author[256];
    U32 addressIndependence;
    U32 structureIndependence;
    U32 runtimes[16];
    U32 extenderRequired;
    U32 nonBreaking;
    U32 breaking;
    U8 reserved[512];
};
static_assert(sizeof(PluginInfo) == 24 && sizeof(Extender) == 48 && sizeof(Message) == 24);
static_assert(sizeof(Messaging) == 32 && sizeof(VersionData) == 1116);
