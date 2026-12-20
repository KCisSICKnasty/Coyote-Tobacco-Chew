#include "abi.h"
#include "../prototypes/laser_commit.h"
#include "../prototypes/laser_memory.h"
#include "../prototypes/laser_trampoline.h"
#include "records.h"
namespace Coyote {
constexpr U32 runtime240 = 0x010B0F00;
constexpr U32 runtime221 = 0x010B0DD0;
constexpr U32 runtime984 = 0x010A3D80;
constexpr U32 runtime163 = 0x010A0A30;
constexpr U64 waterRva = 0x00C81052;
constexpr U8 original[24] = {
    0x0F, 0x85, 0xBD, 0x00, 0x00, 0x00, 0x8B, 0x43,
    0x10, 0xC1, 0xE8, 0x17, 0xA8, 0x01, 0x0F, 0x85,
    0xAF, 0x00, 0x00, 0x00, 0xD1, 0xE9, 0xF6, 0xC1
};
U64 WaterRva(U32 version) {
    return version == runtime240 ? waterRva : version == runtime221 ? 0x00C80CC2 : version == runtime984 ? 0x00BFB082 : version == runtime163 ? 0x00D960C2 : 0;
}
wchar_t config[32768];
wchar_t logfile[32768];
bool started;
bool handled;
U32 runtime;
CoyoteLaser::Registration laserRegistration{};
bool laserReady;
Handle laserImage;

bool Path(wchar_t* output, const wchar_t* filename) {
    Handle module{};
    if (!GetModuleHandleExW(6, reinterpret_cast<const wchar_t*>(&Path), &module)) return false;
    const auto count = GetModuleFileNameW(module, output, 32768);
    if (!count || count >= 32768) return false;
    U32 end = count;
    while (end && output[end - 1] != L'\\' && output[end - 1] != L'/') --end;
    if (!end) return false;
    U32 i = 0;
    while (filename[i]) {
        if (end + i + 1 >= 32768) return false;
        output[end + i] = filename[i];
        ++i;
    }
    output[end + i] = 0;
    return true;
}
void Log(const char* text) {
    if (!logfile[0]) return;
    U32 length = 0;
    while (text[length]) ++length;
    const auto file = CreateFileW(logfile, 4, 3, nullptr, 4, 128, nullptr);
    if (file == reinterpret_cast<Handle>(static_cast<S64>(-1))) return;
    U32 written{};
    WriteFile(file, text, length, &written, nullptr);
    CloseHandle(file);
}
int Classify(const U8* bytes) {
    bool vanilla = true;
    bool patched = true;
    for (U32 i = 0; i < 24; ++i) {
        if (bytes[i] != original[i]) vanilla = false;
        const U8 target = i >= 2 && i < 6 ? 0 : original[i];
        if (bytes[i] != target) patched = false;
    }
    return vanilla ? 1 : patched ? 2 : 0;
}
void WaterPickup() {
    const auto siteRva = WaterRva(runtime);
    if (!siteRva) { Log("InWaterPickup: incompatible runtime\r\n"); return; }
    if (GetPrivateProfileIntW(L"General", L"Enabled", 1, config) != 1 ||
        GetPrivateProfileIntW(L"Fixes", L"InWaterPickup", 0, config) != 1) {
        Log("InWaterPickup: disabled\r\n"); return;
    }
    if (GetModuleHandleW(L"InWaterPickupFix.dll")) {
        Log("InWaterPickup: skipped; standalone original present\r\n"); return;
    }
    const auto module = GetModuleHandleW(nullptr);
    ModuleInfo image{};
    if (!module || !K32GetModuleInformation(GetCurrentProcess(), module, &image, sizeof(image)) ||
        image.base != module || image.size < siteRva + sizeof(original)) {
        Log("InWaterPickup: skipped; invalid executable image\r\n"); return;
    }
    auto* site = static_cast<U8*>(module) + siteRva;
    MemoryRegion memory{};
    if (VirtualQuery(site, &memory, sizeof(memory)) != sizeof(memory) || memory.state != 0x1000 ||
        memory.type != 0x1000000 || memory.allocationBase != module ||
        (memory.protection & 0x101) || !(memory.protection & 0xE0) ||
        reinterpret_cast<U64>(site) < reinterpret_cast<U64>(memory.base) ||
        memory.size < sizeof(original) ||
        reinterpret_cast<U64>(site) - reinterpret_cast<U64>(memory.base) > memory.size - sizeof(original)) {
        Log("InWaterPickup: skipped; invalid executable memory\r\n"); return;
    }
    const auto state = Classify(site);
    if (state == 2) { Log("InWaterPickup: already fixed\r\n"); return; }
    if (state != 1) { Log("InWaterPickup: skipped; unknown or conflicting bytes\r\n"); return; }
    U32 old{};
    if (!VirtualProtect(site + 2, 4, 0x40, &old)) {
        Log("InWaterPickup: skipped; cannot change memory protection\r\n"); return;
    }
    if (Classify(site) != 1) {
        U32 ignored{};
        if (!VirtualProtect(site + 2, 4, old, &ignored)) Log("InWaterPickup: ERROR protection restore failed\r\n");
        Log("InWaterPickup: skipped; instructions changed before write\r\n"); return;
    }
    auto* operand = reinterpret_cast<volatile U32*>(site + 2);
    *operand = 0;
    const auto flushed = FlushInstructionCache(GetCurrentProcess(), site, 6);
    U32 ignored{};
    const auto restored = VirtualProtect(site + 2, 4, old, &ignored);
    if (!flushed || !restored || Classify(site) != 2) {
        Log("InWaterPickup: ERROR patch transaction validation failed\r\n"); return;
    }
    Log(runtime == runtime240 ? "InWaterPickup: applied AE240; original fix psydel; credits F4SE Team/Nukem9\r\n" : runtime == runtime221 ? "InWaterPickup: applied AE221; original fix psydel; credits F4SE Team/Nukem9\r\n" : runtime == runtime984 ? "InWaterPickup: applied NG984; original fix psydel; credits F4SE Team/Nukem9\r\n" : "InWaterPickup: applied OG163; original fix psydel; credits F4SE Team/Nukem9\r\n");
}
bool LaserValidate(const void* pointer,U64 bytes,U32 kind) {
    return CoyoteLaser::ValidateMemory(pointer,bytes,kind,laserImage);
}
bool LaserProtect(void* pointer,U64 bytes,U32 access,U32* previous) {
    return VirtualProtect(pointer,bytes,access,previous)!=0;
}
bool LaserFlush(const void* pointer,U64 bytes) {
    return FlushInstructionCache(GetCurrentProcess(),pointer,bytes)!=0;
}
void LaserMusket() {
    if (GetPrivateProfileIntW(L"General",L"Enabled",1,config)!=1 ||
        GetPrivateProfileIntW(L"Fixes",L"LaserMusketNeverEnding",0,config)!=1) {
        Log("LaserMusketNeverEnding: disabled\r\n"); return;
    }
    const U64 rva=CoyoteLaser::SiteRva(runtime);
    if (!rva) { Log("LaserMusketNeverEnding: skipped; no verified site for this runtime (AE240/AE221/NG984 only)\r\n"); return; }
    if (!laserReady) { Log("LaserMusketNeverEnding: skipped; F4SE trampoline unavailable at Load\r\n"); return; }
    if (GetModuleHandleW(L"LaserMusketNeverEndingFix.dll")) {
        Log("LaserMusketNeverEnding: skipped; standalone original present\r\n"); return;
    }
    laserImage=GetModuleHandleW(nullptr);
    ModuleInfo image{};
    if (!laserImage || !K32GetModuleInformation(GetCurrentProcess(),laserImage,&image,sizeof(image)) ||
        image.base!=laserImage || image.size<rva+32 || reinterpret_cast<U64>(laserImage)>~U64(0)-image.size) {
        Log("LaserMusketNeverEnding: skipped; invalid executable image\r\n"); return;
    }
    auto* site=static_cast<U8*>(laserImage)+rva;
    if (!LaserValidate(site,32,0) || !CoyoteLaser::Signature(site)) {
        Log("LaserMusketNeverEnding: skipped; unknown or conflicting executable bytes\r\n"); return;
    }
    CoyoteLaser::Pools pools{};
    if (!CoyoteLaser::AcquirePools(&laserRegistration,reinterpret_cast<U64>(laserImage),image.size,site,&pools)) {
        Log("LaserMusketNeverEnding: skipped; F4SE pool allocation/range rejected\r\n"); return;
    }
    const CoyoteLaser::Operations operations{LaserValidate,LaserProtect,LaserFlush};
    const auto result=CoyoteLaser::Commit(runtime,reinterpret_cast<U64>(laserImage),image.size,pools.thunk,pools.slot,operations);
    if (result==CoyoteLaser::Applied) Log(runtime==runtime240?"LaserMusketNeverEnding: applied AE240; original fix psydel; F4SE Team/Nukem9\r\n":runtime==runtime221?"LaserMusketNeverEnding: applied AE221; original fix psydel; F4SE Team/Nukem9\r\n":"LaserMusketNeverEnding: applied NG984; original fix psydel; F4SE Team/Nukem9\r\n");
    else if (result==CoyoteLaser::RestoreFailed) Log("LaserMusketNeverEnding: ERROR; memory protection restoration failed; rollback not guaranteed\r\n");
    else if (result==CoyoteLaser::PatchFlushFailed) Log("LaserMusketNeverEnding: ERROR; patch flush failed; original bytes restored but rollback flush unverified\r\n");
    else if (result==CoyoteLaser::ChangedBeforeWrite) Log("LaserMusketNeverEnding: skipped; executable changed before write\r\n");
    else if (result==CoyoteLaser::PoolFlushFailed) Log("LaserMusketNeverEnding: skipped; trampoline cache flush failed\r\n");
    else if (result==CoyoteLaser::ProtectFailed) Log("LaserMusketNeverEnding: skipped; executable protection change failed\r\n");
    else Log("LaserMusketNeverEnding: skipped; transaction validation rejected\r\n");
}
bool recordsDone;
bool rdbReady;
U64 rvaGetForm;
U64 rvaDataHandler;
U64 rvaMemorySingleton;
U64 rvaMemoryAllocate;
wchar_t rdbPath[32768];
constexpr CoyoteRdb::Symbol hudCtorSymbol{1088722,{2224929,0}};
constexpr CoyoteRdb::Symbol hudClearSymbol{973227,{2222460,0}};
U64 rvaHudCtor;
U64 rvaHudClear;
bool hudResolved;
void LoadRuntimeDatabase() {
    if (!Path(rdbPath, L"f4rd-runtime.bin")) { Log("Runtime Database: path unavailable\r\n"); return; }
    const auto file = CreateFileW(rdbPath, 0x80000000u, 1, nullptr, 3, 128, nullptr);
    if (file == reinterpret_cast<Handle>(static_cast<S64>(-1))) {
        Log("Runtime Database: f4rd-runtime.bin not found next to coyotetobaccochew.dll; install Runtime Database (Nexus 108394)\r\n"); return;
    }
    S64 size = 0;
    Handle mapping = nullptr;
    const U8* view = nullptr;
    if (GetFileSizeEx(file, &size) && size > 0) mapping = CreateFileMappingW(file, nullptr, 2, 0, 0, nullptr);
    if (mapping) view = static_cast<const U8*>(MapViewOfFile(mapping, 4, 0, 0, 0));
    ModuleInfo image{};
    Handle exe = GetModuleHandleW(nullptr);
    CoyoteRdb::Database db{};
    if (!view || !exe || !K32GetModuleInformation(GetCurrentProcess(), exe, &image, sizeof(image)) ||
        !CoyoteRdb::Parse(view, static_cast<U64>(size), &db)) {
        Log("Runtime Database: file unreadable or unsupported format\r\n");
    } else if (!CoyoteRdb::Resolve(db, runtime, CoyoteRecords::getFormSymbol, image.size, &rvaGetForm) ||
               !CoyoteRdb::Resolve(db, runtime, CoyoteRecords::dataHandlerSymbol, image.size, &rvaDataHandler)) {
        Log("Runtime Database: this game version is not in the database; record fixes disabled\r\n");
    } else {
        rdbReady = true;
        Log("Runtime Database: addresses resolved for this game version\r\n");
        if (!CoyoteRdb::Resolve(db, runtime, CoyoteRecords::memorySingletonSymbol, image.size, &rvaMemorySingleton) ||
            !CoyoteRdb::Resolve(db, runtime, CoyoteRecords::memoryAllocateSymbol, image.size, &rvaMemoryAllocate)) {
            rvaMemorySingleton = rvaMemoryAllocate = 0;
            Log("Runtime Database: game allocator not resolved; container additions will be skipped\r\n");
        }
    }
    if (db.db) hudResolved = CoyoteRdb::Resolve(db, runtime, hudCtorSymbol, image.size, &rvaHudCtor) &&
                             CoyoteRdb::Resolve(db, runtime, hudClearSymbol, image.size, &rvaHudClear);
    if (view) UnmapViewOfFile(view);
    if (mapping) CloseHandle(mapping);
    CloseHandle(file);
}
void Append(char* line, U32& at, const char* text) {
    while (*text && at < 510) line[at++] = *text++;
    line[at] = 0;
}
void AppendNumber(char* line, U32& at, U32 value) {
    char digits[12];
    U32 n = 0;
    do { digits[n++] = static_cast<char>('0' + value % 10); value /= 10; } while (value && n < 11);
    while (n && at < 510) line[at++] = digits[--n];
    line[at] = 0;
}
void AppendWide(char* line, U32& at, const wchar_t* text) {
    while (*text && at < 510) line[at++] = static_cast<char>(*text++);
    line[at] = 0;
}
void Banner() {
    const auto file = CreateFileW(logfile, 0x40000000u, 3, nullptr, 2, 128, nullptr);
    if (file != reinterpret_cast<Handle>(static_cast<S64>(-1))) CloseHandle(file);
    char line[512];
    U32 at = 0;
    line[0] = 0;
    Append(line, at, "Coyote Tobacco Chew 1.0.0 by kcissicknasty; game runtime ");
    AppendNumber(line, at, runtime >> 24);
    Append(line, at, ".");
    AppendNumber(line, at, (runtime >> 16) & 0xFF);
    Append(line, at, ".");
    AppendNumber(line, at, (runtime >> 4) & 0xFFF);
    Append(line, at, runtime == runtime240 || runtime == runtime221 ? "; AE: all modules available\r\n"
        : runtime == runtime984 ? "; NG: engine fixes available, record fixes skip\r\n"
        : runtime == runtime163 ? "; OG: InWaterPickup only, other modules skip\r\n"
        : "; not verified, every module will skip\r\n");
    Log(line);
}
void RecordFixes() {
    if (recordsDone) return;
    recordsDone = true;
    if (GetPrivateProfileIntW(L"General", L"Enabled", 1, config) != 1) { Log("RecordFixes: disabled by [General] Enabled\r\n"); return; }
    if (runtime != runtime240 && runtime != runtime221) { Log("RecordFixes: skipped; form layouts verified for AE 1.11.221/1.11.240 only\r\n"); return; }
    if (!rdbReady) { Log("RecordFixes: skipped; Runtime Database could not resolve this game version\r\n"); return; }
    U8* image = static_cast<U8*>(GetModuleHandleW(nullptr));
    if (!image) { Log("RecordFixes: executable module unavailable\r\n"); return; }
    CoyoteRecords::Context context{};
    context.getForm = reinterpret_cast<CoyoteRecords::GetFormFn>(image + rvaGetForm);
    if (rvaMemorySingleton && rvaMemoryAllocate) {
        context.memorySingleton = reinterpret_cast<CoyoteRecords::SingletonFn>(image + rvaMemorySingleton);
        context.memoryAllocate = reinterpret_cast<CoyoteRecords::AllocateFn>(image + rvaMemoryAllocate);
    }
    U8* handler = *reinterpret_cast<U8**>(image + rvaDataHandler);
    if (!handler) { Log("RecordFixes: data handler unavailable\r\n"); return; }
    constexpr U32 pluginCount = sizeof(CoyoteRecords::plugins) / sizeof(CoyoteRecords::plugins[0]);
    for (U32 p = 0; p < pluginCount; ++p)
        context.loaded[p] = CoyoteRecords::PluginBase(handler, CoyoteRecords::plugins[p], &context.base[p]);
    if (!context.loaded[0]) { Log("RecordFixes: Fallout4.esm not resolved; skipped\r\n"); return; }
    constexpr U32 groupCount = sizeof(CoyoteRecords::groups) / sizeof(CoyoteRecords::groups[0]);
    for (U32 g = 0; g < groupCount; ++g) {
        const auto& group = CoyoteRecords::groups[g];
        char line[512];
        U32 at = 0;
        line[0] = 0;
        Append(line, at, "RecordFixes: ");
        AppendWide(line, at, group.key);
        if (GetPrivateProfileIntW(L"RecordFixes", group.key, 0, config) != 1) {
            Append(line, at, ": disabled\r\n"); Log(line); continue;
        }
        CoyoteRecords::Tally tally{};
        for (const auto& o : CoyoteRecords::ops) {
            if (o.group != g) continue;
            if (!context.loaded[o.plugin]) { ++tally.absent; continue; }
            U8* form = CoyoteRecords::Lookup(context, o.plugin, o.local);
            if (!form || *(form + 0x1A) != o.formType) { ++tally.missing; continue; }
            const auto result = CoyoteRecords::Apply(context, o, form);
            if (result == CoyoteRecords::Applied) ++tally.applied;
            else if (result == CoyoteRecords::Already) ++tally.already;
            else ++tally.missing;
        }
        Append(line, at, ": applied "); AppendNumber(line, at, tally.applied);
        Append(line, at, ", already changed by load order "); AppendNumber(line, at, tally.already);
        Append(line, at, ", form missing "); AppendNumber(line, at, tally.missing);
        Append(line, at, ", plugin not loaded "); AppendNumber(line, at, tally.absent);
        Append(line, at, "\r\n");
        Log(line);
    }
}
struct QuestMarkerSite { U64 rva; U8 expected[16]; U8 originalCap; };
struct QuestMarkerProfile { U32 runtime; const char* name; QuestMarkerSite sites[2]; };
constexpr QuestMarkerProfile questMarkerProfiles[] = {
    {runtime221, "AE221", {
        {0x009D0453, {0x83,0x79,0x30,0x30,0x0F,0x83,0x84,0x01,0x00,0x00,0x49,0x8D,0x4B,0x08,0x49,0x89}, 0x30},
        {0x009D0629, {0x83,0x7F,0x30,0x10,0x73,0x3D,0x49,0x8B,0x0E,0xE8,0x89,0xA4,0xC9,0xFF,0x84,0xC0}, 0x10},
    }},
    {runtime240, "AE240", {
        {0x009D0763, {0x83,0x79,0x30,0x30,0x0F,0x83,0x84,0x01,0x00,0x00,0x49,0x8D,0x4B,0x08,0x49,0x89}, 0x30},
        {0x009D0939, {0x83,0x7F,0x30,0x10,0x73,0x3D,0x49,0x8B,0x0E,0xE8,0x99,0xA4,0xC9,0xFF,0x84,0xC0}, 0x10},
    }},
    {runtime984, "NG984", {
        {0x0097CCB3, {0x83,0x79,0x30,0x30,0x0F,0x83,0x84,0x01,0x00,0x00,0x49,0x8D,0x4B,0x08,0x49,0x89}, 0x30},
        {0x0097CE89, {0x83,0x7F,0x30,0x10,0x73,0x3D,0x49,0x8B,0x0E,0xE8,0x79,0xA2,0xC9,0xFF,0x84,0xC0}, 0x10},
    }},
};
enum QuestMarkerState { QmlUnknown = 0, QmlOriginal = 1, QmlPatched = 2, QmlMixed = 3 };
int QuestMarkerSiteClassify(const U8* bytes, const QuestMarkerSite& site) {
    bool original = true, patched = true;
    for (U32 i = 0; i < 16; ++i) {
        const U8 wantOriginal = site.expected[i];
        const U8 wantPatched = (i == 3) ? 0x7F : site.expected[i];
        if (bytes[i] != wantOriginal) original = false;
        if (bytes[i] != wantPatched) patched = false;
    }
    if (original) return QmlOriginal;
    if (patched) return QmlPatched;
    return QmlUnknown;
}
int QuestMarkerProfileClassify(const U8* site0, const U8* site1, const QuestMarkerProfile& profile) {
    const int a = site0 ? QuestMarkerSiteClassify(site0, profile.sites[0]) : QmlUnknown;
    const int b = site1 ? QuestMarkerSiteClassify(site1, profile.sites[1]) : QmlUnknown;
    if (a == QmlOriginal && b == QmlOriginal) return QmlOriginal;
    if (a == QmlPatched && b == QmlPatched) return QmlPatched;
    if ((a == QmlOriginal || a == QmlPatched) && (b == QmlOriginal || b == QmlPatched)) return QmlMixed;
    return QmlUnknown;
}
void QuestMarkerLimitFix() {
    if (GetPrivateProfileIntW(L"General", L"Enabled", 1, config) != 1 ||
        GetPrivateProfileIntW(L"Fixes", L"QuestMarkerLimitFix", 0, config) != 1) {
        return;
    }
    const QuestMarkerProfile* profile = nullptr;
    for (const auto& p : questMarkerProfiles) if (p.runtime == runtime) { profile = &p; break; }
    if (!profile) {
        Log("QuestMarkerLimitFix: skipped; no verified sites for this runtime (NG984/AE221/AE240 only)\r\n");
        return;
    }
    if (GetModuleHandleW(L"FO4QuestMarkerLimitFix.dll")) {
        Log("QuestMarkerLimitFix: skipped; standalone Nexus 110916 DLL present\r\n"); return;
    }
    auto* module = static_cast<U8*>(GetModuleHandleW(nullptr));
    ModuleInfo image{};
    if (!module || !K32GetModuleInformation(GetCurrentProcess(), module, &image, sizeof(image)) || image.base != module) {
        Log("QuestMarkerLimitFix: skipped; invalid executable image\r\n"); return;
    }
    for (U32 i = 0; i < 2; ++i) {
        const auto rva = profile->sites[i].rva;
        if (image.size < rva + 16) { Log("QuestMarkerLimitFix: skipped; patch site outside executable image\r\n"); return; }
    }
    U8* sites[2] = { module + profile->sites[0].rva, module + profile->sites[1].rva };
    for (U32 i = 0; i < 2; ++i) {
        MemoryRegion memory{};
        if (VirtualQuery(sites[i], &memory, sizeof(memory)) != sizeof(memory) || memory.state != 0x1000 ||
            memory.type != 0x1000000 || memory.allocationBase != module || (memory.protection & 0x101) || !(memory.protection & 0xE0) ||
            reinterpret_cast<U64>(sites[i]) < reinterpret_cast<U64>(memory.base) || memory.size < 16 ||
            reinterpret_cast<U64>(sites[i]) - reinterpret_cast<U64>(memory.base) > memory.size - 16) {
            Log("QuestMarkerLimitFix: skipped; invalid executable memory\r\n"); return;
        }
    }
    const int state = QuestMarkerProfileClassify(sites[0], sites[1], *profile);
    if (state == QmlPatched) { Log("QuestMarkerLimitFix: already applied\r\n"); return; }
    if (state != QmlOriginal) { Log("QuestMarkerLimitFix: skipped; unknown, mixed, or conflicting bytes\r\n"); return; }
    U32 old[2]{};
    bool protected0 = VirtualProtect(sites[0] + 3, 1, 0x40, &old[0]) != 0;
    bool protected1 = protected0 && VirtualProtect(sites[1] + 3, 1, 0x40, &old[1]) != 0;
    if (!protected0 || !protected1) {
        if (protected0) { U32 ignored{}; VirtualProtect(sites[0] + 3, 1, old[0], &ignored); }
        Log("QuestMarkerLimitFix: skipped; cannot change memory protection\r\n"); return;
    }
    if (QuestMarkerProfileClassify(sites[0], sites[1], *profile) != QmlOriginal) {
        U32 i0{}; U32 i1{}; VirtualProtect(sites[0] + 3, 1, old[0], &i0); VirtualProtect(sites[1] + 3, 1, old[1], &i1);
        Log("QuestMarkerLimitFix: skipped; instructions changed before write\r\n"); return;
    }
    auto* op0 = reinterpret_cast<volatile U8*>(sites[0] + 3);
    auto* op1 = reinterpret_cast<volatile U8*>(sites[1] + 3);
    const U8 orig0 = *op0; const U8 orig1 = *op1;
    *op0 = 0x7F;
    *op1 = 0x7F;
    const auto flushed0 = FlushInstructionCache(GetCurrentProcess(), sites[0], 16);
    const auto flushed1 = FlushInstructionCache(GetCurrentProcess(), sites[1], 16);
    U32 r0{}; U32 r1{};
    const auto restored0 = VirtualProtect(sites[0] + 3, 1, old[0], &r0) != 0;
    const auto restored1 = VirtualProtect(sites[1] + 3, 1, old[1], &r1) != 0;
    const int after = QuestMarkerProfileClassify(sites[0], sites[1], *profile);
    if (!flushed0 || !flushed1 || !restored0 || !restored1 || after != QmlPatched) {
        U32 p0{}; U32 p1{};
        VirtualProtect(sites[0] + 3, 1, 0x40, &p0);
        VirtualProtect(sites[1] + 3, 1, 0x40, &p1);
        *op0 = orig0; *op1 = orig1;
        FlushInstructionCache(GetCurrentProcess(), sites[0], 16);
        FlushInstructionCache(GetCurrentProcess(), sites[1], 16);
        U32 i0{}; U32 i1{}; VirtualProtect(sites[0] + 3, 1, old[0], &i0); VirtualProtect(sites[1] + 3, 1, old[1], &i1);
        Log("QuestMarkerLimitFix: ERROR patch transaction failed; rollback attempted\r\n"); return;
    }
    char line[512];
    U32 at = 0;
    line[0] = 0;
    Append(line, at, "QuestMarkerLimitFix: applied ");
    Append(line, at, profile->name);
    Append(line, at, "; cap 48/16 -> 127; adapted from Nexus 110916 (Copyright (c) 2026 StEdmundCool, MIT)\r\n");
    Log(line);
}
void HUDMessagesFix() {
    if (GetPrivateProfileIntW(L"General", L"Enabled", 1, config) != 1 ||
        GetPrivateProfileIntW(L"Fixes", L"HUDMessages", 0, config) != 1) {
        return;
    }
    if (GetModuleHandleW(L"HUDMessagesFix.dll")) {
        Log("HUDMessages: skipped; standalone HUDMessagesFix.dll present\r\n"); return;
    }
    if (!hudResolved) {
        Log("HUDMessages: skipped; ID resolution failed (WorkbenchMenuBase ctor or ClearMessages not in Runtime Database for this game version)\r\n"); return;
    }
    auto* module = static_cast<U8*>(GetModuleHandleW(nullptr));
    ModuleInfo image{};
    if (!module || !K32GetModuleInformation(GetCurrentProcess(), module, &image, sizeof(image)) || image.base != module ||
        rvaHudCtor + 0x300 > image.size) {
        Log("HUDMessages: skipped; invalid executable image\r\n"); return;
    }
    U8* ctor = module + rvaHudCtor;
    const U64 target = reinterpret_cast<U64>(module + rvaHudClear);
    MemoryRegion memory{};
    if (VirtualQuery(ctor, &memory, sizeof(memory)) != sizeof(memory) || memory.state != 0x1000 ||
        memory.type != 0x1000000 || memory.allocationBase != module || (memory.protection & 0x101) || !(memory.protection & 0xF0) ||
        reinterpret_cast<U64>(ctor) + 0x300 > reinterpret_cast<U64>(memory.base) + memory.size) {
        Log("HUDMessages: skipped; invalid executable memory\r\n"); return;
    }
    U32 matches = 0;
    U32 site = 0;
    for (U32 i = 0; i + 5 <= 0x300; ++i) {
        if (ctor[i] != 0xE8) continue;
        const int rel = static_cast<int>(CoyoteRdb::R32(ctor + i + 1));
        if (reinterpret_cast<U64>(ctor) + i + 5 + static_cast<S64>(rel) == target) { ++matches; site = i; }
    }
    char line[512];
    U32 at = 0;
    line[0] = 0;
    if (matches != 1) {
        Append(line, at, "HUDMessages: skipped; match-count mismatch, ClearMessages calls found: ");
        AppendNumber(line, at, matches);
        Append(line, at, " (need exactly 1)\r\n");
        Log(line); return;
    }
    constexpr U8 nop[5] = {0x0F, 0x1F, 0x44, 0x00, 0x00};
    U8 saved[5];
    for (U32 k = 0; k < 5; ++k) saved[k] = ctor[site + k];
    U32 old{};
    if (!VirtualProtect(ctor + site, 5, 0x40, &old)) { Log("HUDMessages: skipped; cannot change memory protection\r\n"); return; }
    auto* write = reinterpret_cast<volatile U8*>(ctor + site);
    for (U32 k = 0; k < 5; ++k) write[k] = nop[k];
    const auto flushed = FlushInstructionCache(GetCurrentProcess(), ctor + site, 5);
    U32 ignored{};
    const auto restored = VirtualProtect(ctor + site, 5, old, &ignored) != 0;
    bool written = true;
    for (U32 k = 0; k < 5; ++k) if (ctor[site + k] != nop[k]) written = false;
    if (!flushed || !restored || !written) {
        U32 p{};
        VirtualProtect(ctor + site, 5, 0x40, &p);
        for (U32 k = 0; k < 5; ++k) write[k] = saved[k];
        FlushInstructionCache(GetCurrentProcess(), ctor + site, 5);
        VirtualProtect(ctor + site, 5, old, &ignored);
        Log("HUDMessages: ERROR patch transaction failed; rollback attempted\r\n"); return;
    }
    Append(line, at, "HUDMessages: applied; workbench menus no longer clear HUD messages (WorkbenchMenuBase + ");
    AppendNumber(line, at, site);
    Append(line, at, "); adapted from victor-ai-mods/fo4-hud-messages-fix (Unlicense)\r\n");
    Log(line);
}
void OnMessage(Message* message) {
    if (!message) return;
    if (message->type == 10 && message->data) { RecordFixes(); return; }
    if (message->type != 1 || handled) return;
    handled = true;
    WaterPickup();
    LaserMusket();
    QuestMarkerLimitFix();
    HUDMessagesFix();
}
}
extern "C" __declspec(dllexport) const VersionData F4SEPlugin_Version = {
    1, 0, "coyotetobaccochew", "kcissicknasty", 7, 6,
    {}, 0, 0, 0, {}
};
extern "C" __declspec(dllexport) bool F4SEPlugin_Query(const Extender* extender, PluginInfo* info) {
    if (!extender || !info) return false;
    info->infoVersion = 1;
    info->name = "coyotetobaccochew";
    info->version = 0;
    return !extender->isEditor;
}
extern "C" __declspec(dllexport) bool F4SEPlugin_Load(const Extender* extender) {
    if (!extender || extender->isEditor ||
        !extender->query || !extender->pluginHandle || Coyote::started) return false;
    if (!Coyote::Path(Coyote::config, L"coyotetobaccochew.ini") ||
        !Coyote::Path(Coyote::logfile, L"coyotetobaccochew.log")) return false;
    auto* messages = static_cast<Messaging*>(extender->query(1));
    if (!messages || messages->version < 1 || !messages->listen) {
        Coyote::Log("Initialization failed: messaging unavailable\r\n"); return false;
    }
    Coyote::runtime = extender->runtime;
    Coyote::Banner();
    Coyote::LoadRuntimeDatabase();
    const auto handle = extender->pluginHandle();
    if (handle == 0xFFFFFFFF || !messages->listen(handle, "F4SE", Coyote::OnMessage)) {
        Coyote::Log("Initialization failed: listener unavailable\r\n"); return false;
    }
    if (GetPrivateProfileIntW(L"General",L"Enabled",1,Coyote::config)==1 &&
        GetPrivateProfileIntW(L"Fixes",L"LaserMusketNeverEnding",0,Coyote::config)==1) {
        Coyote::laserReady=CoyoteLaser::CaptureWithCachedHandleDuringLoad(extender,handle,&Coyote::laserRegistration);
    }
    Coyote::started = true;
    return true;
}
