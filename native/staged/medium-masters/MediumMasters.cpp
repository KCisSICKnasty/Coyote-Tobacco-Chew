// MediumMasters: Starfield-style medium master plugins for Fallout 4 1.10.163 (F4SE 0.6.23).
//
// A plugin whose TES4 record flags include 0x400 (Starfield's medium flag) and not 0x200 (light) loads as a medium
// master: it shares load-order slot FD with up to 255 others and its records get form IDs FDxxyyyy, where xx is the
// medium index (0-255) and yyyy the record's own object ID (0x0001-0xFFFF). So each medium plugin holds up to 65,535
// new records without using a full slot.
//
// How it works. The engine already has two plugin kinds: full files in slots 00-FD and light (small) files in FE.
// Medium files are kept in the engine's light-file array, so every loop over light files (opening and loading them,
// writing the save's plugin list) covers them unchanged. What differs is the form ID they get and how an ID finds
// its file again; those places are patched:
//   - TESFile::LoadTESInfo keeps the 0x400 flag (the engine masks header flags to 0x391)
//   - TESFile::AdjustFormIDFileIndex gives medium records FDxxyyyy (every load-time form ID goes through it)
//   - the 4 places that put a file in the full or light array also put medium files in the light array
//   - the 8 places that mask a form ID down to the file's own object ID use 0xFFFF for medium files
//   - the 7 places that go from a form ID back to its file understand FD (4 whole functions, 3 inlined copies)
//   - saves: a small companion file (<save>.fos.mm) records the medium files in index order, so a save's FD IDs
//     map by plugin name when the medium load order changes
// Every patch site is compared byte for byte with the 1.10.163 executable first; if any differs, nothing is patched.

#include <windows.h>
#include <shlobj.h>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <cstdarg>
#include <cctype>
#include <string>
#include <vector>

// ---------------------------------------------------------------------------------------------------------------
// Minimal F4SE 0.6.23 plugin interface (layouts from f4se/PluginAPI.h)

typedef uint32_t PluginHandle;

struct F4SEInterface {
    uint32_t f4seVersion;
    uint32_t runtimeVersion;
    uint32_t editorVersion;
    uint32_t isEditor;
    void* (*QueryInterface)(uint32_t id);
    PluginHandle (*GetPluginHandle)(void);
    uint32_t (*GetReleaseIndex)(void);
};

struct PluginInfo {
    uint32_t infoVersion;
    const char* name;
    uint32_t version;
};

struct F4SEMessagingInterface {
    struct Message {
        const char* sender;
        uint32_t type;
        uint32_t dataLen;
        void* data;
    };
    typedef void (*EventCallback)(Message* msg);
    enum {
        kMessage_PostLoad, kMessage_PostPostLoad, kMessage_PreLoadGame, kMessage_PostLoadGame,
        kMessage_PreSaveGame, kMessage_PostSaveGame, kMessage_DeleteGame, kMessage_InputLoaded,
        kMessage_NewGame, kMessage_GameLoaded, kMessage_GameDataReady
    };
    uint32_t interfaceVersion;
    bool (*RegisterListener)(PluginHandle listener, const char* sender, EventCallback handler);
    bool (*Dispatch)(PluginHandle sender, uint32_t messageType, void* data, uint32_t dataLen, const char* receiver);
};

static const uint32_t kInterface_Messaging = 1;
static const uint32_t kRuntime_1_10_163 = 0x010A0A30;
static const uint32_t kPluginVersion = 1;

// ---------------------------------------------------------------------------------------------------------------
// Game layout (1.10.163)

static uintptr_t g_base = 0;
static inline uintptr_t Addr(uint64_t va) { return g_base + (uintptr_t)(va - 0x140000000ULL); }

struct TESFile;  // opaque; fields read by offset below
static inline uint32_t& FileFlags(TESFile* f) { return *(uint32_t*)((char*)f + 0x334); }          // TES4 record flags
static inline uint8_t& FileCompileIndex(TESFile* f) { return *(uint8_t*)((char*)f + 0x370); }
static inline uint16_t& FileSmallIndex(TESFile* f) { return *(uint16_t*)((char*)f + 0x372); }
static inline const char* FileName(TESFile* f) { return (const char*)f + 0x70; }

static const uint32_t kFlag_Light = 0x200;
static const uint32_t kFlag_Medium = 0x400;

// TESFileCollection: BSTArray<TESFile*> files (0x00 data, 0x10 size), BSTArray<TESFile*> smallFiles (0x18, 0x28)
struct TESFileCollection {
    TESFile** files;
    uint32_t filesCapacity;
    uint32_t pad0C;
    uint32_t filesSize;
    uint32_t pad14;
    TESFile** smallFiles;
    uint32_t smallCapacity;
    uint32_t pad24;
    uint32_t smallSize;
    uint32_t pad2C;
};
static_assert(sizeof(TESFileCollection) == 0x30, "TESFileCollection layout");

static inline char* DataHandler() { return *(char**)Addr(0x1458cf080); }
static inline TESFileCollection* LiveCollection() {
    char* dh = DataHandler();
    return dh ? (TESFileCollection*)(dh + 0xfc0) : nullptr;
}

typedef void* (*GetFormByNumericID_t)(uint32_t id);              // TESForm::GetFormByNumericID   0x140152c90
typedef TESFile* (*TESForm_GetFile_t)(void* form, int index);     // TESForm::GetFile              0x140153690
typedef TESFile* (*GetFileForTempID_t)(uint32_t id);              // TESFile::GetFileForTempID     0x140133390

// ---------------------------------------------------------------------------------------------------------------
// Log: Documents\My Games\Fallout4\F4SE\MediumMasters.log

static FILE* g_log = nullptr;
static std::string g_myGamesDir;   // the Documents "My Games\Fallout4" folder, with a trailing backslash

static void OpenLog() {
    char docs[MAX_PATH];
    if (SUCCEEDED(SHGetFolderPathA(NULL, CSIDL_MYDOCUMENTS, NULL, SHGFP_TYPE_CURRENT, docs))) {
        g_myGamesDir = std::string(docs) + "\\My Games\\Fallout4\\";
        std::string dir = g_myGamesDir + "F4SE\\";
        CreateDirectoryA(dir.c_str(), NULL);
        g_log = fopen((dir + "MediumMasters.log").c_str(), "w");
    }
}

static void Log(const char* fmt, ...) {
    if (!g_log) return;
    va_list args;
    va_start(args, fmt);
    vfprintf(g_log, fmt, args);
    va_end(args);
    fputc('\n', g_log);
    fflush(g_log);
}

// ---------------------------------------------------------------------------------------------------------------
// Medium file tables. They are derived from the engine's light array (TESDataHandler +0xfd8) and nothing else: the
// medium index of a file is its place among the medium-flagged files in that array, in array order. The table is
// rebuilt whenever the array changes (it does on Main::PerformGameReset, when mods change from the in-game Mods
// menu), into a new table that then replaces the old one, so threads reading the old one never see a half-built one.
// A file's position in the array is its small index (0x372), which the engine also copies to its per-thread clones.

static const uint32_t kMaxMedium = 256;
static const uint32_t kMaxSmall = 4096;

struct MediumTable {
    TESFile** smallData;   // the array it was built from
    uint32_t smallSize;
    uint32_t count;
    TESFile* medium[kMaxMedium];
    uint16_t posToMedium[kMaxSmall];
};
static MediumTable s_emptyTable;
static MediumTable* volatile s_table = &s_emptyTable;
static volatile LONG s_dirty = 1;
static SRWLOCK s_rebuildLock = SRWLOCK_INIT;
static bool s_warnedFullSlots = false;
static bool s_warnedMediumLimit = false;

// Names of the medium files of the save being loaded, in that save's medium index order (from <save>.fos.mm)
static std::vector<std::string> s_saveMediumNames;
static bool s_haveSaveMediumNames = false;

static inline bool IsMediumFlagged(TESFile* f) {
    uint32_t flags = FileFlags(f);
    return (flags & kFlag_Medium) && !(flags & kFlag_Light);
}

// HEDR's next object ID (TESFile +0x330, low 24 bits; the engine later puts the compile index in the top byte)
static inline uint32_t NextObjectID(TESFile* f) { return *(uint32_t*)((char*)f + 0x330) & 0xFFFFFF; }

static void BuildTable(MediumTable* t, TESFileCollection* coll) {
    t->smallData = coll ? coll->smallFiles : nullptr;
    t->smallSize = coll ? coll->smallSize : 0;
    t->count = 0;
    memset(t->medium, 0, sizeof(t->medium));
    memset(t->posToMedium, 0xFF, sizeof(t->posToMedium));
    for (uint32_t i = 0; i < t->smallSize && i < kMaxSmall; i++) {
        TESFile* f = t->smallData[i];
        if (f && IsMediumFlagged(f) && t->count < kMaxMedium) {
            t->posToMedium[i] = (uint16_t)t->count;
            t->medium[t->count++] = f;
        }
    }
}

static MediumTable* Table() {
    TESFileCollection* coll = LiveCollection();
    MediumTable* t = s_table;
    TESFile** data = coll ? coll->smallFiles : nullptr;
    uint32_t size = coll ? coll->smallSize : 0;
    if (!s_dirty && t->smallData == data && t->smallSize == size) return t;
    AcquireSRWLockExclusive(&s_rebuildLock);
    t = s_table;
    if (s_dirty || t->smallData != data || t->smallSize != size) {
        // A new table each time; the old one is kept (a few KB per data reload), as other threads may still read it
        MediumTable* next = (MediumTable*)VirtualAlloc(NULL, sizeof(MediumTable), MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
        if (!next) {
            ReleaseSRWLockExclusive(&s_rebuildLock);
            return t;
        }
        BuildTable(next, coll);
        MemoryBarrier();
        s_table = next;
        InterlockedExchange(&s_dirty, 0);
        t = next;
    }
    ReleaseSRWLockExclusive(&s_rebuildLock);
    return t;
}

// A medium file placed in the live light array: not light-flagged, compile index FE (as light files have; see
// Hook_SetCompileIndex), and its light-array position holds a medium file.
static inline bool IsActiveMedium(TESFile* f, uint32_t* indexOut) {
    if (!f) return false;
    if (FileFlags(f) & kFlag_Light) return false;
    if (FileCompileIndex(f) != 0xFE) return false;
    uint16_t pos = FileSmallIndex(f);
    if (pos >= kMaxSmall) return false;
    MediumTable* t = Table();
    uint16_t m = t->posToMedium[pos];
    if (m >= t->count) return false;
    // The file at that position must be this one (or, for the engine's per-thread copy of a file, one of that name):
    // TESDataHandler::RemoveListFile closes up the array without renumbering the files after the gap.
    TESFile* atPos = t->medium[m];
    if (atPos != f && _stricmp(FileName(atPos), FileName(f)) != 0) return false;
    if (indexOut) *indexOut = m;
    return true;
}

// ---------------------------------------------------------------------------------------------------------------
// Replacements

// TESFile::AdjustFormIDFileIndex (0x140131fa0): a file's own form ID -> its load-order form ID.
static void __cdecl Hook_AdjustFormIDFileIndex(TESFile* file, uint32_t* formID) {
    uint32_t sourceTop = *formID >> 24;   // FD when the ID is already a medium one (a save or another collection)
    ((uint8_t*)formID)[3] = 0;
    uint32_t flags = FileFlags(file);
    uint32_t m;
    if (flags & kFlag_Light) {
        *formID &= 0xFFF;
        *formID |= 0xFE000000;
        *formID |= (uint32_t)FileSmallIndex(file) << 12;
    } else if (IsActiveMedium(file, &m)) {
        uint32_t object = *formID & 0xFFFFFF;
        if (object > 0xFFFF && sourceTop != 0xFD) {
            static int warned = 0;
            if (warned++ < 20)
                Log("WARNING: %s has object ID %06X, above the medium limit FFFF; it is cut to %04X and may collide",
                    FileName(file), object, object & 0xFFFF);
        }
        *formID = 0xFD000000 | (m << 16) | (object & 0xFFFF);
    } else {
        *formID |= (uint32_t)FileCompileIndex(file) << 24;
    }
}

// Does this collection hold medium files (any light-array entry flagged medium)?
static bool CollectionHasMedium(TESFileCollection* coll) {
    if (coll == LiveCollection()) return Table()->count != 0;
    for (uint32_t i = 0; i < coll->smallSize; i++) {
        TESFile* f = coll->smallFiles[i];
        if (f && !(FileFlags(f) & kFlag_Light) && (FileFlags(f) & kFlag_Medium)) return true;
    }
    return false;
}

// The m-th medium file of a collection
static TESFile* MediumOf(TESFileCollection* coll, uint32_t m) {
    if (coll == LiveCollection()) {
        MediumTable* t = Table();
        return m < t->count ? t->medium[m] : nullptr;
    }
    uint32_t n = 0;
    for (uint32_t i = 0; i < coll->smallSize; i++) {
        TESFile* f = coll->smallFiles[i];
        if (f && !(FileFlags(f) & kFlag_Light) && (FileFlags(f) & kFlag_Medium)) {
            if (n == m) return f;
            n++;
        }
    }
    return nullptr;
}

// The file a form ID belongs to, in a collection (0x140128bb0, and the core of the other lookups).
static TESFile* __cdecl Hook_CollectionLookup(TESFileCollection* coll, uint32_t formID) {
    uint32_t top = formID >> 24;
    if (top == 0xFE) {
        uint32_t i = (formID >> 12) & 0xFFF;
        return i < coll->smallSize ? coll->smallFiles[i] : nullptr;
    }
    if (top == 0xFD && CollectionHasMedium(coll))
        return MediumOf(coll, (formID >> 16) & 0xFF);
    return top < coll->filesSize ? coll->files[top] : nullptr;
}

static TESFile* __cdecl Hook_LiveLookup(uint32_t formID) {
    TESFileCollection* coll = LiveCollection();
    return coll ? Hook_CollectionLookup(coll, formID) : nullptr;
}

// TESDataHandler::GetCompiledFileForFormID (0x14011ae30)
static TESFile* __cdecl Hook_GetCompiledFileForFormID(char* dataHandler, uint32_t formID) {
    return Hook_CollectionLookup((TESFileCollection*)(dataHandler + 0xfc0), formID);
}

// BGSConstructFormsInAllFilesMap::GetFileForFormID (0x140179780)
static TESFile* __cdecl Hook_ConstructFormsGetFile(void* self, uint32_t formID) {
    (void)self;
    void* form = ((GetFormByNumericID_t)Addr(0x140152c90))(formID);
    if (form) return ((TESForm_GetFile_t)Addr(0x140153690))(form, -1);
    if ((formID >> 24) == 0) {
        TESFile* f = ((GetFileForTempID_t)Addr(0x140133390))(formID);
        if (f) return f;
    }
    return Hook_LiveLookup(formID);
}

static TESFile* LiveMediumByName(const std::string& name) {
    MediumTable* t = Table();
    for (uint32_t i = 0; i < t->count; i++)
        if (t->medium[i] && _stricmp(FileName(t->medium[i]), name.c_str()) == 0) return t->medium[i];
    return nullptr;
}

// Save load: a form ID in the save's load order -> the current load order (0x140cde410). 0 if its file is gone.
static uint32_t __cdecl Hook_SaveConvertFormID(TESFileCollection* saveColl, uint32_t formID) {
    TESFile* file = nullptr;
    if ((formID >> 24) == 0xFD && s_haveSaveMediumNames) {
        uint32_t m = (formID >> 16) & 0xFF;
        if (m < s_saveMediumNames.size()) file = LiveMediumByName(s_saveMediumNames[m]);
    } else {
        file = Hook_CollectionLookup(saveColl, formID);
    }
    if (!file) return 0;
    uint32_t id = formID;
    Hook_AdjustFormIDFileIndex(file, &id);
    return id;
}

// Replaces the GetSmallFile call where a file is put in the full or light array (4 sites): medium files go in the
// light array. The medium table is rebuilt from that array afterwards.
static bool __cdecl Hook_IsSmallForCollection(TESFile* file) {
    uint32_t flags = FileFlags(file);
    if (flags & kFlag_Light) return true;
    TESFileCollection* coll = LiveCollection();
    if (!coll) return false;
    if (IsMediumFlagged(file)) {
        // A plugin whose header says it has used object IDs above FFFF can't be medium (its records would be cut and
        // collide): the flag may be there by accident, so it loads as a full plugin
        if (NextObjectID(file) > 0x10000) {
            Log("WARNING: %s has the medium flag but its header's next object ID is %06X (above 010000); it loads as "
                "a full plugin. If it is meant to be medium, run the FO4Edit script on it again.",
                FileName(file), NextObjectID(file));
            FileFlags(file) &= ~kFlag_Medium;
            return false;
        }
        uint32_t mediums = 0;
        for (uint32_t i = 0; i < coll->smallSize; i++)
            if (coll->smallFiles[i] && IsMediumFlagged(coll->smallFiles[i])) mediums++;
        if (mediums >= kMaxMedium) {
            if (!s_warnedMediumLimit) Log("ERROR: more than 256 medium plugins; %s and later ones load as full plugins", FileName(file));
            s_warnedMediumLimit = true;
            return false;
        }
        if (coll->smallSize >= kMaxSmall - 1) {
            Log("ERROR: light/medium array full; %s loads as a full plugin", FileName(file));
            return false;
        }
        InterlockedExchange(&s_dirty, 1);
        Log("medium %02X: %s (form IDs FD%02X0001-FD%02XFFFF)", mediums, FileName(file), mediums, mediums);
        return true;
    }
    if (coll->filesSize >= 0xFD && !s_warnedFullSlots) {
        Log("ERROR: %s gets full slot %02X or later; with medium masters only 253 full plugins (00-FC) fit, so slot FD "
            "form IDs clash with medium ones", FileName(file), coll->filesSize);
        s_warnedFullSlots = true;
    }
    return false;
}

// TESObjectREFR::InitItemImpl asks whether a reference is new in its file by comparing the form ID's top byte with
// the file's compile index: medium files keep compile index FE (like light files) but their IDs start with FD.
static uint8_t __cdecl Hook_CompileIndexForIDs(TESFile* file) {
    if (IsActiveMedium(file, nullptr)) return 0xFD;
    return FileCompileIndex(file);
}

// The 8 places that mask a form ID to the file's own object ID: 0xFFF light, 0xFFFF medium, 0xFFFFFF full.
static uint32_t __cdecl Hook_LocalIDMask(TESFile* file) {
    if (!file) return 0xFFFFFF;
    if (FileFlags(file) & kFlag_Light) return 0xFFF;
    if (IsActiveMedium(file, nullptr)) return 0xFFFF;
    return 0xFFFFFF;
}

// Precombined mesh names: the cell's form ID masked to its file's own ID (vanilla masks everything with 0xFFFFFF).
static uint32_t __cdecl Hook_PrecombineLocalID(uint32_t formID, TESFile* file) {
    if (file && IsActiveMedium(file, nullptr)) return formID & 0xFFFF;
    return formID & 0xFFFFFF;
}

static void CheckPatchesIntact(const char* when);

// F4SE's ResolveFormId (co-save data of other F4SE plugins) knows only FE: medium form IDs go through this first
typedef bool (*ResolveFormId_t)(uint32_t formId, uint32_t* formIdOut);
static ResolveFormId_t s_f4seResolveFormId = nullptr;

static bool Hook_F4SEResolveFormId(uint32_t formId, uint32_t* formIdOut) {
    if ((formId >> 24) == 0xFD && (Table()->count != 0 || s_haveSaveMediumNames)) {
        uint32_t m = (formId >> 16) & 0xFF;
        TESFile* file = nullptr;
        if (s_haveSaveMediumNames) {
            if (m < s_saveMediumNames.size()) file = LiveMediumByName(s_saveMediumNames[m]);
        } else {
            MediumTable* t = Table();
            file = m < t->count ? t->medium[m] : nullptr;
        }
        if (!file) return false;
        uint32_t id = formId;
        Hook_AdjustFormIDFileIndex(file, &id);
        *formIdOut = id;
        return true;
    }
    return s_f4seResolveFormId ? s_f4seResolveFormId(formId, formIdOut) : false;
}

typedef bool (*ResolveHandle_t)(uint64_t handle, uint64_t* handleOut);
static ResolveHandle_t s_f4seResolveHandle = nullptr;

// F4SE's ResolveHandle (object handles in co-saves: the form ID is the low 32 bits)
static bool Hook_F4SEResolveHandle(uint64_t handle, uint64_t* handleOut) {
    if (((handle >> 24) & 0xFF) == 0xFD && (Table()->count != 0 || s_haveSaveMediumNames)) {
        uint32_t id = 0;
        if (!Hook_F4SEResolveFormId((uint32_t)handle, &id)) return false;
        *handleOut = (handle & 0xFFFFFFFF00000000ULL) | id;
        return true;
    }
    return s_f4seResolveHandle ? s_f4seResolveHandle(handle, handleOut) : false;
}

// ---------------------------------------------------------------------------------------------------------------
// Save companion file: <save>.fos.mm, one medium plugin name per line in medium index order

static std::string SavePath(const char* saveName) {
    std::string local = "Saves\\";
    char buf[MAX_PATH];
    const char* inis[] = {"Fallout4Custom.ini", "Fallout4.ini"};
    for (const char* ini : inis) {
        std::string path = g_myGamesDir + ini;
        if (GetPrivateProfileStringA("General", "sLocalSavePath", "", buf, sizeof(buf), path.c_str()) > 0) {
            local = buf;
            break;
        }
    }
    if (!local.empty() && local.back() != '\\' && local.back() != '/') local += "\\";
    return g_myGamesDir + local + saveName + ".fos.mm";
}

static void WriteSaveMediumList(const char* saveName) {
    std::string path = SavePath(saveName);
    MediumTable* t = Table();
    if (t->count == 0) {
        DeleteFileA(path.c_str());
        return;
    }
    FILE* f = fopen(path.c_str(), "w");
    if (!f) {
        Log("could not write %s", path.c_str());
        return;
    }
    for (uint32_t i = 0; i < t->count; i++) fprintf(f, "%s\n", t->medium[i] ? FileName(t->medium[i]) : "");
    fclose(f);
}

static void ReadSaveMediumList(const char* saveName) {
    s_saveMediumNames.clear();
    s_haveSaveMediumNames = false;
    std::string path = SavePath(saveName);
    FILE* f = fopen(path.c_str(), "r");
    if (!f) return;   // no medium plugins in that save, or saved before this plugin: the save's own order is used
    char line[MAX_PATH + 4];
    while (fgets(line, sizeof(line), f)) {
        size_t n = strlen(line);
        while (n && (line[n - 1] == '\n' || line[n - 1] == '\r')) line[--n] = 0;
        s_saveMediumNames.push_back(line);
    }
    fclose(f);
    s_haveSaveMediumNames = true;
    Log("save %s: %u medium plugins recorded", saveName, (unsigned)s_saveMediumNames.size());
}

static void OnF4SEMessage(F4SEMessagingInterface::Message* msg) {
    switch (msg->type) {
    case F4SEMessagingInterface::kMessage_PreSaveGame:
        if (msg->data) WriteSaveMediumList((const char*)msg->data);
        break;
    case F4SEMessagingInterface::kMessage_PreLoadGame:
        if (msg->data) ReadSaveMediumList((const char*)msg->data);
        break;
    case F4SEMessagingInterface::kMessage_PostLoadGame:
    case F4SEMessagingInterface::kMessage_NewGame:
        s_saveMediumNames.clear();
        s_haveSaveMediumNames = false;
        break;
    case F4SEMessagingInterface::kMessage_DeleteGame:
        if (msg->data) DeleteFileA(SavePath((const char*)msg->data).c_str());
        break;
    case F4SEMessagingInterface::kMessage_GameDataReady:
        if (msg->data) Log("data loaded: %u medium plugins", Table()->count);
        CheckPatchesIntact("data loaded");
        break;
    case F4SEMessagingInterface::kMessage_PostLoad:
        CheckPatchesIntact("all F4SE plugins loaded");
        break;
    }
}

// ---------------------------------------------------------------------------------------------------------------
// Patching

struct Site {
    const char* name;
    uint64_t va;
    const char* original;   // hex of the bytes the patch replaces
};

// Every byte a patch overwrites, as in the 1.10.163 executable.
static const Site kSites[] = {
    {"LoadTESInfo clear mask", 0x14012f2b6, "81a7340300006efcffff"},
    {"LoadTESInfo keep mask", 0x14012f2cd, "2591030000"},
    {"AdjustFormIDFileIndex", 0x140131fa0, "c64203008b"},
    {"AddCompiledFile", 0x1401158e3, "e898c60100"},
    {"CompileFiles 1", 0x140116dd0, "e8abb10100"},
    {"CompileFiles 2", 0x140116ef0, "e88bb00100"},
    {"HotLoadPlugin", 0x14011c31b, "e8605c0100"},
    {"TESObjectREFR::InitItemImpl compile index", 0x1403ed60e, "e8bd2ed4ff"},
    {"SCOL InitItemImpl mask", 0x1402fcea4, "e8d750e3ff84c0740eb9ff0f0000eb0c"},
    {"SCOL BuildCreatedNIFName mask", 0x1402fe880, "e8fb36e3ff84c0740eb9ff0f0000eb0c"},
    {"FaceGen file name mask", 0x1405b5867, "e814c7b7ffb9ffffff00baff0f000084c00f45ca"},
    {"Response audio mask", 0x140612580, "e8fbf9b1ff84c0b8ff0f0000"},
    {"FaceGen tint mask", 0x140693af9, "e882e4a9ffb9ff0f0000bfffffff0084c0"},
    {"Holotape mask", 0x140b835fc, "e87fe95aff84c0b8ff0f0000"},
    {"Cell block key mask", 0x1403ae771, "e80a38d8ff84c0b8ff0f0000"},
    {"Cell sub-block key mask", 0x1403ae801, "e87a37d8ff84c0b8ff0f0000"},
    {"Collection lookup", 0x140128bb0, "8bc24c8bc1"},
    {"GetCompiledFileForFormID", 0x14011ae30, "488bc18bca"},
    {"ConstructForms GetFileForFormID", 0x140179780, "40534883ec"},
    {"Save form ID conversion", 0x140cde410, "4883ec288b"},
    {"ReadForm lookup", 0x14030c093,
     "8bc848897c2438c1e91881f9fe0000007515c1e80c25ff0f00003b4248734f8bc8488b4238eb093b4a307342488b4220488b3cc8"},
    {"Precombine lookup", 0x14036a263,
     "488b15164e56058bc881e5ffffff00c1e91881f9fe000000751bc1e80c25ff0f00003b82e80f0000734e8bc8488b82d80f0000eb0f3b8ad00f0000733b488b82c00f0000488b1cc8"},
    {"Voice path lookup", 0x14061362a,
     "488b154fba2b058bc8c1e91881f9fe000000751bc1e80c25ff0f00003b82e80f000073728bc8488b82d80f0000eb0f3b8ad00f0000735f488b82c00f0000488b1cc8"},
};

static std::vector<uint8_t> Hex(const char* s) {
    std::vector<uint8_t> out;
    for (size_t i = 0; s[i] && s[i + 1]; i += 2) {
        char b[3] = {s[i], s[i + 1], 0};
        out.push_back((uint8_t)strtoul(b, nullptr, 16));
    }
    return out;
}

static bool VerifySites() {
    bool ok = true;
    for (const Site& s : kSites) {
        std::vector<uint8_t> want = Hex(s.original);
        if (memcmp((void*)Addr(s.va), want.data(), want.size()) != 0) {
            Log("ERROR: %s at %llX does not match 1.10.163; nothing patched", s.name, (unsigned long long)s.va);
            ok = false;
        }
    }
    return ok;
}

// Code cave within +/-2 GB of the executable, so rel32 calls and jumps reach it
static uint8_t* s_cave = nullptr;
static size_t s_caveUsed = 0;
static const size_t kCaveSize = 0x1000;

static bool AllocCave() {
    SYSTEM_INFO si;
    GetSystemInfo(&si);
    uintptr_t gran = si.dwAllocationGranularity;
    uintptr_t start = g_base & ~(gran - 1);
    for (uintptr_t a = start - gran; a > start - 0x70000000ULL; a -= gran) {
        void* p = VirtualAlloc((void*)a, kCaveSize, MEM_RESERVE | MEM_COMMIT, PAGE_EXECUTE_READWRITE);
        if (p) {
            s_cave = (uint8_t*)p;
            return true;
        }
    }
    return false;
}

struct Code {
    std::vector<uint8_t> b;
    void put(std::initializer_list<uint8_t> x) { b.insert(b.end(), x); }
    void u32(uint32_t v) { for (int i = 0; i < 4; i++) b.push_back((uint8_t)(v >> (8 * i))); }
    void u64(uint64_t v) { for (int i = 0; i < 8; i++) b.push_back((uint8_t)(v >> (8 * i))); }
};

static uint8_t* EmitCave(const Code& c) {
    s_caveUsed = (s_caveUsed + 15) & ~(size_t)15;
    if (s_caveUsed + c.b.size() > kCaveSize) return nullptr;
    uint8_t* p = s_cave + s_caveUsed;
    memcpy(p, c.b.data(), c.b.size());
    s_caveUsed += c.b.size();
    return p;
}

// jmp [rip+0]; dq target
static uint8_t* AbsJumpStub(void* target) {
    Code c;
    c.put({0xFF, 0x25, 0, 0, 0, 0});
    c.u64((uint64_t)target);
    return EmitCave(c);
}

// sub rsp,28h; call [rip+X]; add rsp,28h; <tail>; ret; X: dq target
static uint8_t* CallCave(void* target, std::initializer_list<uint8_t> tail) {
    Code c;
    c.put({0x48, 0x83, 0xEC, 0x28});
    size_t callAt = c.b.size();
    c.put({0xFF, 0x15, 0, 0, 0, 0});
    c.put({0x48, 0x83, 0xC4, 0x28});
    c.put(tail);
    c.put({0xC3});
    while (c.b.size() % 8) c.put({0xCC});
    size_t dataAt = c.b.size();
    c.u64((uint64_t)target);
    int32_t disp = (int32_t)(dataAt - (callAt + 6));
    memcpy(&c.b[callAt + 2], &disp, 4);
    return EmitCave(c);
}

struct Written {
    uintptr_t at;
    std::vector<uint8_t> bytes;
};
static std::vector<Written> s_written;

static void WriteBytes(uintptr_t at, const std::vector<uint8_t>& bytes) {
    s_written.push_back({at, bytes});
    DWORD old;
    VirtualProtect((void*)at, bytes.size(), PAGE_EXECUTE_READWRITE, &old);
    memcpy((void*)at, bytes.data(), bytes.size());
    VirtualProtect((void*)at, bytes.size(), old, &old);
    FlushInstructionCache(GetCurrentProcess(), (void*)at, bytes.size());
}

static void Rel32(std::vector<uint8_t>& v, size_t at, uintptr_t from, void* to) {
    int64_t d = (int64_t)(uintptr_t)to - (int64_t)(from + at + 4);
    int32_t d32 = (int32_t)d;
    memcpy(&v[at], &d32, 4);
}

// call or jmp rel32 at va
static void Write5(uint64_t va, uint8_t opcode, void* to) {
    uintptr_t at = Addr(va);
    std::vector<uint8_t> v = {opcode, 0, 0, 0, 0};
    Rel32(v, 1, at, to);
    WriteBytes(at, v);
}

// A site region of `length` bytes: `prefix`, then call cave, then optional bytes, a short jmp to `resume`, int3/nop fill
static void PatchRegion(uint64_t va, size_t length, std::initializer_list<uint8_t> prefix, void* cave,
                        std::initializer_list<uint8_t> afterCall, uint64_t resume) {
    uintptr_t at = Addr(va);
    std::vector<uint8_t> v(prefix);
    size_t callAt = v.size();
    v.push_back(0xE8);
    v.insert(v.end(), {0, 0, 0, 0});
    Rel32(v, callAt + 1, at, cave);
    v.insert(v.end(), afterCall);
    if (resume) {
        int64_t d = (int64_t)(resume - (va + v.size() + 2));
        v.push_back(0xEB);
        v.push_back((uint8_t)(int8_t)d);
    }
    while (v.size() < length) v.push_back(0x90);
    WriteBytes(at, v);
}

static void CheckPatchesIntact(const char* when) {
    int changed = 0;
    for (const Written& w : s_written)
        if (memcmp((void*)w.at, w.bytes.data(), w.bytes.size()) != 0) {
            Log("ERROR (%s): the patch at %llX was overwritten by another plugin; medium plugins are not safe to use",
                when, (unsigned long long)(w.at - g_base + 0x140000000ULL));
            changed++;
        }
    if (!changed) Log("patches intact (%s)", when);
}

static bool ApplyPatches() {
    if (!VerifySites()) return false;
    if (!AllocCave()) {
        Log("ERROR: no memory near the executable for patch code; nothing patched");
        return false;
    }
    // 1. Keep the medium flag when the TES4 header is read: clear and keep mask 0x391 -> 0x791
    WriteBytes(Addr(0x14012f2bc), {0x6E, 0xF8, 0xFF, 0xFF});
    WriteBytes(Addr(0x14012f2ce), {0x91, 0x07, 0x00, 0x00});

    // 2. Whole-function replacements
    Write5(0x140131fa0, 0xE9, AbsJumpStub((void*)&Hook_AdjustFormIDFileIndex));
    Write5(0x140128bb0, 0xE9, AbsJumpStub((void*)&Hook_CollectionLookup));
    Write5(0x14011ae30, 0xE9, AbsJumpStub((void*)&Hook_GetCompiledFileForFormID));
    Write5(0x140179780, 0xE9, AbsJumpStub((void*)&Hook_ConstructFormsGetFile));
    Write5(0x140cde410, 0xE9, AbsJumpStub((void*)&Hook_SaveConvertFormID));

    // 3. Full or light array: the GetSmallFile call becomes Hook_IsSmallForCollection (file in rcx, bool in al)
    void* isSmall = AbsJumpStub((void*)&Hook_IsSmallForCollection);
    Write5(0x1401158e3, 0xE8, isSmall);
    Write5(0x140116dd0, 0xE8, isSmall);
    Write5(0x140116ef0, 0xE8, isSmall);
    Write5(0x14011c31b, 0xE8, isSmall);
    Write5(0x1403ed60e, 0xE8, AbsJumpStub((void*)&Hook_CompileIndexForIDs));

    // 4. Local ID masks: the call and the mask choice become one call that leaves the mask in the register used next
    void* maskToEcx = CallCave((void*)&Hook_LocalIDMask, {0x89, 0xC1});   // mov ecx, eax
    void* maskToEax = CallCave((void*)&Hook_LocalIDMask, {});
    void* maskToEdi = CallCave((void*)&Hook_LocalIDMask, {0x89, 0xC7});   // mov edi, eax
    PatchRegion(0x1402fcea4, 0x10, {}, maskToEcx, {}, 0x1402fcec0);       // SCOL InitItemImpl
    PatchRegion(0x1402fe880, 0x10, {}, maskToEcx, {}, 0x1402fe89c);       // SCOL BuildCreatedNIFName
    PatchRegion(0x1405b5867, 0x14, {}, maskToEcx, {}, 0);                 // FaceGen file name (falls through)
    PatchRegion(0x140612580, 0x0E, {}, maskToEax, {}, 0x140612593);       // response audio
    PatchRegion(0x140693af9, 0x11, {}, maskToEdi, {0x31, 0xC9}, 0);       // FaceGen tint: xor ecx,ecx sets ZF so cmovne keeps edi
    PatchRegion(0x140b835fc, 0x0E, {}, maskToEax, {}, 0x140b8360f);       // holotape
    PatchRegion(0x1403ae771, 0x0E, {}, maskToEax, {}, 0x1403ae784);       // cell block key
    PatchRegion(0x1403ae801, 0x0E, {}, maskToEax, {}, 0x1403ae814);       // cell sub-block key

    // 5. Inlined form ID -> file lookups
    // ReadForm: collection at rdx+20h, form ID in eax, file -> rdi (rdi saved first, as the original does)
    void* readFormCave = CallCave((void*)&Hook_CollectionLookup, {0x48, 0x8B, 0xF8});   // mov rdi, rax
    PatchRegion(0x14030c093, 0x34,
                {0x48, 0x89, 0x7C, 0x24, 0x38,    // mov [rsp+38h], rdi
                 0x48, 0x8D, 0x4A, 0x20,          // lea rcx, [rdx+20h]
                 0x8B, 0xD0},                     // mov edx, eax
                readFormCave, {}, 0x14030c0c7);

    // Precombine: form ID in eax, file -> rbx, masked cell ID -> ebp
    {
        Code c;
        c.put({0x48, 0x83, 0xEC, 0x28});          // sub rsp, 28h
        c.put({0x89, 0x4C, 0x24, 0x20});          // mov [rsp+20h], ecx
        size_t call1 = c.b.size();
        c.put({0xFF, 0x15, 0, 0, 0, 0});          // call [L1]  LiveLookup(id)
        c.put({0x48, 0x8B, 0xD8});                // mov rbx, rax
        c.put({0x8B, 0x4C, 0x24, 0x20});          // mov ecx, [rsp+20h]
        c.put({0x48, 0x8B, 0xD0});                // mov rdx, rax
        size_t call2 = c.b.size();
        c.put({0xFF, 0x15, 0, 0, 0, 0});          // call [L2]  PrecombineLocalID(id, file)
        c.put({0x8B, 0xE8});                      // mov ebp, eax
        c.put({0x48, 0x83, 0xC4, 0x28});          // add rsp, 28h
        c.put({0xC3});
        while (c.b.size() % 8) c.put({0xCC});
        size_t l1 = c.b.size();
        c.u64((uint64_t)&Hook_LiveLookup);
        size_t l2 = c.b.size();
        c.u64((uint64_t)&Hook_PrecombineLocalID);
        int32_t d1 = (int32_t)(l1 - (call1 + 6)), d2 = (int32_t)(l2 - (call2 + 6));
        memcpy(&c.b[call1 + 2], &d1, 4);
        memcpy(&c.b[call2 + 2], &d2, 4);
        void* cave = EmitCave(c);
        PatchRegion(0x14036a263, 0x48, {0x8B, 0xC8}, cave, {}, 0x14036a2ab);   // mov ecx, eax; call; jmp
    }

    // Voice path: form ID in eax, file -> rbx
    void* audioCave = CallCave((void*)&Hook_LiveLookup, {0x48, 0x8B, 0xD8});   // mov rbx, rax
    PatchRegion(0x14061362a, 0x42, {0x8B, 0xC8}, audioCave, {}, 0x14061366c);

    Log("patched %u sites; code at %p (%u bytes)", (unsigned)(sizeof(kSites) / sizeof(kSites[0])), s_cave, (unsigned)s_caveUsed);
    return true;
}

// F4SE 0.6.23's serialization interface: version, then 12 function pointers; ResolveFormId is the last.
struct F4SESerializationInterface {
    uint32_t version;
    void* fns[10];                   // SetUniqueID ... ReadRecordData
    ResolveHandle_t ResolveHandle;
    ResolveFormId_t ResolveFormId;
};
static const uint32_t kInterface_Serialization = 4;

static void WrapF4SEResolveFormId(const F4SEInterface* f4se) {
    F4SESerializationInterface* ser = (F4SESerializationInterface*)f4se->QueryInterface(kInterface_Serialization);
    if (!ser || ser->version != 1) {
        Log("WARNING: F4SE serialization interface not found; other plugins' co-save data for medium forms may not survive a reload");
        return;
    }
    // Only wrap a pointer that leads into F4SE's own module (the expected layout)
    HMODULE owner = nullptr;
    if (!GetModuleHandleExA(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
                            (LPCSTR)ser->ResolveFormId, &owner) || owner == GetModuleHandleA(NULL) || owner == nullptr) {
        Log("WARNING: F4SE serialization interface has an unexpected layout; not wrapped");
        return;
    }
    char ownerName[MAX_PATH] = {0};
    GetModuleFileNameA(owner, ownerName, MAX_PATH);
    for (char* c = ownerName; *c; c++) *c = (char)tolower((unsigned char)*c);
    if (!strstr(ownerName, "f4se_1_10_163")) {
        Log("WARNING: ResolveFormId leads to %s, not F4SE; not wrapped", ownerName);
        return;
    }
    HMODULE handleOwner = nullptr;
    bool handleOk = GetModuleHandleExA(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
                                       (LPCSTR)ser->ResolveHandle, &handleOwner) && handleOwner == owner;
    s_f4seResolveFormId = ser->ResolveFormId;
    if (handleOk) s_f4seResolveHandle = ser->ResolveHandle;
    DWORD old;
    VirtualProtect(&ser->ResolveHandle, 2 * sizeof(void*), PAGE_READWRITE, &old);
    ser->ResolveFormId = &Hook_F4SEResolveFormId;
    if (handleOk) ser->ResolveHandle = &Hook_F4SEResolveHandle;
    VirtualProtect(&ser->ResolveHandle, 2 * sizeof(void*), old, &old);
    Log("wrapped F4SE ResolveFormId%s for medium form IDs", handleOk ? " and ResolveHandle" : "");
}

// ---------------------------------------------------------------------------------------------------------------
// F4SE entry points

static PluginHandle g_handle = 0;

extern "C" {

__declspec(dllexport) bool F4SEPlugin_Query(const F4SEInterface* f4se, PluginInfo* info) {
    info->infoVersion = 1;
    info->name = "MediumMasters";
    info->version = kPluginVersion;
    if (f4se->isEditor) return false;
    if (f4se->runtimeVersion != kRuntime_1_10_163) return false;
    g_handle = f4se->GetPluginHandle();
    return true;
}

#ifdef MM_TEST
// Test entry: patch an executable image mapped at `base` (the test harness maps Fallout4.exe itself)
__declspec(dllexport) bool MM_TestPatch(uintptr_t base, const char* logPath) {
    g_log = fopen(logPath, "w");
    g_base = base;
    return ApplyPatches();
}
__declspec(dllexport) bool MM_TestResolve(uint32_t id, uint32_t* out) { return Hook_F4SEResolveFormId(id, out); }
__declspec(dllexport) bool MM_TestResolveHandle(uint64_t h, uint64_t* out) { return Hook_F4SEResolveHandle(h, out); }
__declspec(dllexport) uint8_t MM_TestCompileIndexForIDs(TESFile* f) { return Hook_CompileIndexForIDs(f); }
__declspec(dllexport) bool MM_TestIsSmallForCollection(TESFile* f) { return Hook_IsSmallForCollection(f); }
__declspec(dllexport) void MM_TestCheckIntact() { CheckPatchesIntact("test"); }
__declspec(dllexport) uint8_t* MM_TestCave(size_t* used) {
    *used = s_caveUsed;
    return s_cave;
}
__declspec(dllexport) void MM_TestSetSaveNames(const char* const* names, uint32_t count) {
    s_saveMediumNames.assign(names, names + count);
    s_haveSaveMediumNames = count != 0;
}
#endif

__declspec(dllexport) bool F4SEPlugin_Load(const F4SEInterface* f4se) {
    OpenLog();
    Log("MediumMasters %u for Fallout 4 1.10.163", kPluginVersion);
    g_base = (uintptr_t)GetModuleHandleA(NULL);
    if (!ApplyPatches()) return true;   // the game runs on without medium support; medium-flagged plugins load as full ones
    F4SEMessagingInterface* messaging = (F4SEMessagingInterface*)f4se->QueryInterface(kInterface_Messaging);
    if (messaging) messaging->RegisterListener(g_handle, "F4SE", OnF4SEMessage);
    else Log("WARNING: no F4SE messaging; saves will not record the medium load order");
    WrapF4SEResolveFormId(f4se);
    return true;
}

}