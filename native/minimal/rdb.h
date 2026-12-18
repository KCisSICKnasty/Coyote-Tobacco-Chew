#pragma once
#include "abi.h"
namespace CoyoteRdb {
struct Symbol { U64 og; U64 ngae[2]; };
struct Database { const U8* base; U64 size; const U8* db; U64 dbSize; const U8* legacy; U64 legacyCount; };
inline U16 R16(const U8* p) { return static_cast<U16>(p[0] | (p[1] << 8)); }
inline U32 R32(const U8* p) { return static_cast<U32>(p[0]) | (static_cast<U32>(p[1]) << 8) | (static_cast<U32>(p[2]) << 16) | (static_cast<U32>(p[3]) << 24); }
inline U64 R64(const U8* p) { return static_cast<U64>(R32(p)) | (static_cast<U64>(R32(p + 4)) << 32); }
inline bool Magic(const U8* p) {
    const char m[8] = {'F', '4', 'R', 'D', 'B', 'I', 'N', 0};
    for (U32 i = 0; i < 8; ++i) if (p[i] != static_cast<U8>(m[i])) return false;
    return true;
}
inline bool Parse(const U8* data, U64 size, Database* out) {
    if (!data || size < 120) return false;
    U64 start = 0;
    const U8* legacy = nullptr;
    U64 legacyCount = 0;
    if (!Magic(data)) {
        legacyCount = R64(data);
        if (legacyCount > (size - 8) / 16) return false;
        start = 8 + legacyCount * 16;
        if (start + 112 > size || !Magic(data + start)) return false;
        legacy = data + 8;
    }
    const U8* db = data + start;
    const U64 dbSize = size - start;
    if (R16(db + 8) != 1 || R16(db + 10) > 5 || R32(db + 12) != 112 || R32(db + 20) != 0x01020304 || R64(db + 96) != dbSize) return false;
    const U64 records = R32(db + 24), aliases = R32(db + 28), known = R32(db + 32);
    const U64 recOff = R64(db + 48), aliasOff = R64(db + 56), knownOff = R64(db + 64);
    if (recOff != 112 || recOff + records * 40 > dbSize || aliasOff + aliases * 24 > dbSize || knownOff + known * 16 > dbSize) return false;
    *out = {data, size, db, dbSize, legacy, legacyCount};
    return true;
}
inline bool Legacy(const Database& d, U64 id, U64* rva) {
    U64 lo = 0, hi = d.legacyCount;
    while (lo < hi) {
        const U64 mid = lo + (hi - lo) / 2;
        if (R64(d.legacy + mid * 16) < id) lo = mid + 1; else hi = mid;
    }
    if (lo >= d.legacyCount || R64(d.legacy + lo * 16) != id) return false;
    *rva = R64(d.legacy + lo * 16 + 8);
    return true;
}
inline bool FindRecord(const Database& d, U64 id, const U16* version, U64* index) {
    const U8* db = d.db;
    const U64 aliases = R32(db + 28);
    const U8* alias = db + R64(db + 56);
    U64 lo = 0, hi = aliases;
    while (lo < hi) {
        const U64 mid = lo + (hi - lo) / 2;
        if (R64(alias + mid * 24) < id) lo = mid + 1; else hi = mid;
    }
    for (U32 scoped = 0; scoped < 2; ++scoped) {
        for (U64 i = lo; i < aliases && R64(alias + i * 24) == id; ++i) {
            const U8* a = alias + i * 24;
            if ((R32(a + 20) & 1) != scoped) continue;
            const U32 parts = scoped ? 2 : 4;
            bool match = true;
            for (U32 k = 0; k < parts; ++k) if (R16(a + 8 + k * 2) != version[k]) match = false;
            if (match) { *index = R32(a + 16); return true; }
        }
    }
    const U64 records = R32(db + 24);
    const U8* rec = db + R64(db + 48);
    lo = 0; hi = records;
    while (lo < hi) {
        const U64 mid = lo + (hi - lo) / 2;
        if (R64(rec + mid * 40) < id) lo = mid + 1; else hi = mid;
    }
    if (lo >= records || R64(rec + lo * 40) != id) return false;
    *index = lo;
    return true;
}
inline bool Known(const Database& d, U64 id, const U16* version, U64* rva) {
    U64 index = 0;
    if (!FindRecord(d, id, version, &index) || index >= R32(d.db + 24)) return false;
    const U8* rec = d.db + R64(d.db + 48) + index * 40;
    const U32 first = R32(rec + 16), count = R32(rec + 20);
    const U8* known = d.db + R64(d.db + 64);
    if (static_cast<U64>(first) + count > R32(d.db + 32)) return false;
    for (U32 k = 0; k < count; ++k) {
        const U8* e = known + static_cast<U64>(first + k) * 16;
        bool match = true;
        for (U32 p = 0; p < 4; ++p) if (R16(e + p * 2) != version[p]) match = false;
        if (match) { *rva = R32(e + 8); return true; }
    }
    return false;
}
inline void Version(U32 runtime, U16* out) {
    out[0] = static_cast<U16>((runtime >> 24) & 0xFF);
    out[1] = static_cast<U16>((runtime >> 16) & 0xFF);
    out[2] = static_cast<U16>((runtime >> 4) & 0xFFF);
    out[3] = static_cast<U16>(runtime & 0xF);
}
inline bool Resolve(const Database& d, U32 runtime, const Symbol& s, U64 imageSize, U64* rva) {
    U16 v[4];
    Version(runtime, v);
    U64 found = 0;
    bool ok = false;
    if (v[0] == 1 && v[1] == 10 && v[2] == 163 && v[3] == 0) {
        ok = d.legacy && s.og && Legacy(d, s.og, &found);
    } else {
        for (U32 i = 0; i < 2 && !ok; ++i) if (s.ngae[i]) ok = Known(d, s.ngae[i], v, &found);
    }
    if (!ok || !found || found >= imageSize) return false;
    *rva = found;
    return true;
}
}
