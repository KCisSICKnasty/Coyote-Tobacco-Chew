#pragma once
#include "abi.h"
#include "record_fixes.h"
namespace CoyoteRecords {
using GetFormFn = U8* (*)(U32);
struct Tally { U32 applied; U32 already; U32 missing; U32 absent; };
struct BGSPerk_PlayableLayout { U8 pad[0x5B]; U8 playable; U8 pad2[0x98 - 0x5C]; };
static_assert(sizeof(BGSPerk_PlayableLayout) == 0x98, "BGSPerk size");
inline U8* ReadPointer(const U8* address) { return *reinterpret_cast<U8* const*>(address); }
inline bool SameName(const char* a, const char* b) {
    for (U32 i = 0; i < 260; ++i) {
        char x = a[i], y = b[i];
        if (x >= 'A' && x <= 'Z') x = static_cast<char>(x + 32);
        if (y >= 'A' && y <= 'Z') y = static_cast<char>(y + 32);
        if (x != y) return false;
        if (!x) return true;
    }
    return false;
}
inline bool PluginBase(U8* handler, const char* name, U32* out) {
    if (!handler) return false;
    for (U32 light = 0; light < 2; ++light) {
        U8* array = handler + 0xFC0 + light * 0x18;
        U8* data = ReadPointer(array);
        const U32 size = *reinterpret_cast<U32*>(array + 0x10);
        if (!data || size > 0x10000) continue;
        for (U32 i = 0; i < size; ++i) {
            U8* file = ReadPointer(data + i * 8);
            if (!file || !SameName(reinterpret_cast<const char*>(file + 0x70), name)) continue;
            if (light) {
                const U32 small = *reinterpret_cast<U16*>(file + 0x372);
                *out = 0xFE000000u | (small << 12);
            } else {
                const U32 index = *(file + 0x370);
                if (index == 0xFF) return false;
                *out = index << 24;
            }
            return true;
        }
    }
    return false;
}
using SingletonFn = void* (*)();
using AllocateFn = U8* (*)(void*, U64, U32, bool);
struct Context {
    GetFormFn getForm;
    SingletonFn memorySingleton;
    AllocateFn memoryAllocate;
    U32 base[sizeof(plugins) / sizeof(plugins[0])];
    bool loaded[sizeof(plugins) / sizeof(plugins[0])];
};
inline U8* Lookup(const Context& c, U8 plugin, U32 local) {
    if (plugin >= sizeof(plugins) / sizeof(plugins[0]) || !c.loaded[plugin]) return nullptr;
    const U32 b = c.base[plugin];
    const U32 id = (b >> 24) == 0xFE ? (b | (local & 0xFFF)) : (b | (local & 0xFFFFFF));
    return c.getForm(id);
}
inline bool Equal(const U8* a, U64 value, U32 size) {
    for (U32 i = 0; i < size; ++i) if (a[i] != static_cast<U8>(value >> (8 * i))) return false;
    return true;
}
inline void Store(U8* a, U64 value, U32 size) {
    for (U32 i = 0; i < size; ++i) a[i] = static_cast<U8>(value >> (8 * i));
}
enum Result { Applied, Already, Missing };
inline Result Apply(const Context& c, const Op& o, U8* form) {
    U8* field = form + o.offset;
    if (o.op == 1) {
        if (Equal(field, o.value, o.size)) return Already;
        if (!Equal(field, o.expect, o.size)) return Already;
        Store(field, o.value, o.size);
        return Applied;
    }
    if (o.op == 7) {
        const U64 mask = static_cast<U64>(o.count);
        U64 current = 0;
        for (U32 i = 0; i < o.size; ++i) current |= static_cast<U64>(field[i]) << (8 * i);
        if ((current & mask) == o.value) return Already;
        if ((current & mask) != o.expect) return Already;
        Store(field, (current & ~mask) | o.value, o.size);
        return Applied;
    }
    U8* expect = o.expectPlugin == 0xFF ? nullptr : Lookup(c, o.expectPlugin, static_cast<U32>(o.expect));
    U8* value = o.valuePlugin == 0xFF ? nullptr : Lookup(c, o.valuePlugin, static_cast<U32>(o.value));
    if (o.expectPlugin != 0xFF && !expect) return Missing;
    if (o.valuePlugin != 0xFF && !value) return Missing;
    if (o.op == 2) {
        U8** slot = reinterpret_cast<U8**>(field);
        if (*slot == value) return Already;
        if (*slot != expect) return Already;
        *slot = value;
        return Applied;
    }
    if (o.op == 3 || o.op == 4) {
        U8* entries = ReadPointer(field + 0x18);
        U8* countByte = field + 0x29;
        const U32 count = *countByte;
        if (!entries) return Already;
        for (U32 i = 0; i < count; ++i) {
            U8* e = entries + i * 0x18;
            if (ReadPointer(e) != expect) continue;
            if (*reinterpret_cast<U16*>(e + 0x12) != o.level || *reinterpret_cast<U16*>(e + 0x10) != static_cast<U16>(o.count)) continue;
            if (o.op == 3) {
                *reinterpret_cast<U8**>(e) = value;
                return Applied;
            }
            for (U32 j = i; j + 1 < count; ++j)
                for (U32 k = 0; k < 0x18; ++k) entries[j * 0x18 + k] = entries[(j + 1) * 0x18 + k];
            for (U32 k = 0; k < 0x18; ++k) entries[(count - 1) * 0x18 + k] = 0;
            *countByte = static_cast<U8>(count - 1);
            return Applied;
        }
        return Already;
    }
    if (o.op == 5) {
        U8* data = ReadPointer(field);
        const U32 size = *reinterpret_cast<U32*>(field + 0x10);
        if (!data) return Already;
        for (U32 i = 0; i < size; ++i) {
            U8** slot = reinterpret_cast<U8**>(data + i * 8);
            if (*slot == expect) { *slot = value; return Applied; }
        }
        return Already;
    }
    if (o.op == 6) {
        U8* data = ReadPointer(field + 0x08);
        const U32 size = *reinterpret_cast<U32*>(field + 0x10);
        if (!data) return Already;
        for (U32 i = 0; i < size; ++i) {
            U8* entry = ReadPointer(data + i * 8);
            if (!entry || ReadPointer(entry + 0x08) != expect) continue;
            if (*reinterpret_cast<int*>(entry) != static_cast<int>(o.count)) continue;
            *reinterpret_cast<U8**>(entry + 0x08) = value;
            return Applied;
        }
        return Already;
    }
    if (o.op == 9) {
        U8* data = ReadPointer(field + 0x08);
        const U32 size = *reinterpret_cast<U32*>(field + 0x10);
        if (size && !data) return Already;
        if (size > 0x10000) return Already;
        for (U32 i = 0; i < size; ++i) {
            U8* entry = ReadPointer(data + i * 8);
            if (entry && ReadPointer(entry + 0x08) == value) return Already;
        }
        if (!c.memorySingleton || !c.memoryAllocate) return Missing;
        void* manager = c.memorySingleton();
        if (!manager) return Missing;
        U8* entry = c.memoryAllocate(manager, 0x18, 0, false);
        U8* array = c.memoryAllocate(manager, static_cast<U64>(size + 1) * 8, 0, false);
        if (!entry || !array) return Missing;
        for (U32 k = 0; k < 0x18; ++k) entry[k] = 0;
        *reinterpret_cast<int*>(entry) = static_cast<int>(o.count);
        *reinterpret_cast<U8**>(entry + 0x08) = value;
        for (U32 i = 0; i < size; ++i) *reinterpret_cast<U8**>(array + i * 8) = ReadPointer(data + i * 8);
        *reinterpret_cast<U8**>(array + static_cast<U64>(size) * 8) = entry;
        *reinterpret_cast<U8**>(field + 0x08) = array;
        *reinterpret_cast<U32*>(field + 0x10) = size + 1;
        return Applied;
    }
    return Missing;
}
}
