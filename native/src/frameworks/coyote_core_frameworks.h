#pragma once
// Coyote Tobacco Chew — Core Framework Header Templates
// Native C++ memory-hooking and utility frameworks for F4SE engine fixes.
// No CRT imports. OS imports only. Freestanding-compatible.

#ifndef COYOTE_CORE_FRAMEWORKS_H
#define COYOTE_CORE_FRAMEWORKS_H

// ============================================================================
// Framework 1: Master Cross-Plugin Handle Interceptor
// Captures the initial F4SE registration address during Load() and stores it
// inside a thread-safe static global pool, allowing downstream sub-modules to
// query the loader handle without invoking runtime lookups.
// ============================================================================
namespace Coyote {
namespace Frameworks {

class CrossPluginHandleInterceptor {
public:
    static void* GetCachedHandle();
    static void CacheHandle(void* handle);
    static bool IsHandleCached();
private:
    static void* s_cachedHandle;
};

// ============================================================================
// Framework 5: Asynchronous JSON File Stream Reader
// A lightweight, non-blocking C++ JSON streaming interface configured to read
// modular configuration data (like _dmui.json layouts) without locking up the
// game's primary loop thread.
// ============================================================================
class AsyncJsonStreamReader {
public:
    static bool ReadConfigFile(const wchar_t* path, char* outBuffer, unsigned int maxLen);
    static bool ValidateJsonSyntax(const char* buffer);
private:
    static char s_readBuffer[4096];
};

// ============================================================================
// Framework 9: Dear ImGui Master C-ABI Bridge
// Exposes a clean, unmanaged C-link interface layout that allows independent
// mod plugins to render customized diagnostic text fields and tab menus inside
// a single shared ImGui rendering viewport.
// ============================================================================
extern "C" {
    void CoyoteImGui_RegisterTab(const char* tabName);
    void CoyoteImGui_DrawText(const char* text);
    bool CoyoteImGui_IsVisible();
}

// ============================================================================
// Framework 18: Memory Protection Restoration Guard
// Tracks active virtual memory allocations (VirtualQuery) to ensure temporary
// engine hook patches flush and restore clean memory page protections cleanly
// upon termination.
// ============================================================================
class MemoryProtectionGuard {
public:
    static bool ProtectRegion(void* address, size_t size, unsigned long newProtect, unsigned long* oldProtect);
    static bool RestoreRegion(void* address, size_t size, unsigned long oldProtect);
    static bool FlushCache(void* address, size_t size);
};

} // namespace Frameworks
} // namespace Coyote

#endif // COYOTE_CORE_FRAMEWORKS_H
