# Coyote medium plugin tier (FD) - research and build plan

KC 2026-11-01: lift the 254 full-plugin limit in THIS Coyote version using the FD medium tier. KC accepts that saves made with it need Coyote forever, every DLL that decodes plugin IDs must be audited, and many in-game test rounds with expected breakage. Coyote 1.0.0 (record fixes, Runtime Database) waits for this.

## Target design
- FD | mediumIndex(8 bits) << 16 | localID(16 bits). Up to 256 medium plugins, each with local IDs 0x0000-0xFFFF (65,536 records).
- Full plugins keep 00-FC (253 slots). FE stays light (ESL), FF stays runtime-created.
- Admission: plugins that would land past the last full slot become medium if every record and override fits (local IDs <= 0xFFFF and every master resolvable); otherwise refused with a clear log line. A full plugin that would take index FD is moved to medium (or refused) so FD is never a full slot.
- Masters: a medium plugin can be a master of later plugins; file-local master indexes must map to the FD encoding.
- Saves: plugin table gains a medium list; loading a save without Coyote must fail safely (documented, cannot be avoided).

## Phase 1 - static engine map (AE 1.11.240 first, then NG 1.10.984 and OG 1.10.163)
Tools: llvm-objdump 20.1.8 from the hash-pinned LLVM install (no new downloads); Runtime Database / Address Library for named entry points.
1. Load-order admission: where plugins.txt / the Creations list is read, where the full list is capped (254 / FD) and where compileIndex / smallFileCompileIndex are assigned (TESDataHandler load, TESFile fields 0x370/0x372).
2. ID conversion: TESForm::AddCompileIndex (AE240 RVA 0x3136E0) and the TESFile helpers it calls (0x2F6A90, 0x2F91C0); every other site that builds runtime IDs from file-local IDs (records, master references inside subrecords, CELL/WRLD children, persistent refs).
3. Ownership: TESForm::GetFile (0x3123D0), TESFile "is form in mod" checks, inline `>> 24` / `== 0xFE` tests in the exe (byte-pattern sweep of .text for shr 0x18 / cmp 0xFE sequences).
4. Lookups by name: TESDataHandler LookupModByName / LookupForm / GetModIndex users.
5. Save system: plugin list write/read, light list, formID array remap on load, changeforms, F4SE co-save (InternalSerialization writes modIndex byte + lightIndex only for FE).
6. Papyrus: Game.GetFormFromFile, Game.IsPluginInstalled, GetModName/Index style natives.

## Phase 2 - compatibility audit (static)
Every F4SE DLL in the Suite that reads plugin indexes: Addictol, RobCo Patcher, Base Object Swapper, SPID-style distributors, MCM, Buffout-style loggers, F4SE itself (GetFormFromFile, serialization). Classify: transparent / needs Coyote shim / incompatible. Coyote never patches another DLL's code silently; incompatibilities are listed for KC.

## Phase 3 - implementation
- Hooks through the existing F4SE trampoline path (laser_trampoline infrastructure), each site signature-verified per runtime and refused if bytes differ.
- Single INI switch [MediumPlugins] Enabled=0 by default until test rounds pass; log every admitted/refused plugin and every patched site.

## Phase 4 - test rounds (in game, KC's tester)
- Synthetic test pack generated with MERGEnasty-style writers: 300+ tiny plugins (some masters of others, some with persistent refs and a quest), plus a Papyrus checker quest that verifies GetFormFromFile, references, inventory items and save/load round trips, writing results to the Papyrus log.
- Round 1: load + main menu + new game. Round 2: save/load with 300 plugins. Round 3: KC's real Suite profile copy. Each round ships as a dated test zip with exact checklist; these are test builds, not releases.

## Status 2026-11-01
- llvm-objdump disassembles the installed AE240 exe; AddCompileIndex located and partially read. Nothing hooked yet.

## Phase 1 findings so far (AE 1.11.240, static, llvm-objdump)
- 0x3136E0 TESForm::AddCompileIndex: IDs 0x001-0x7FF are engine-reserved and skipped; otherwise master = id >> 24, file = GetMaster(file, idx+1) or the file itself, then calls 0x2F91C0.
- 0x2F6A90 TESFile::GetMaster(n): n==0 -> self; n <= masterCount(0x358) -> masterPtrs(0x360)[n-1]; else null.
- 0x2F91C0 TESFile adjust-ID: clears top byte; if flags(0x334) bit 9 (0x200, light) -> FE | lightIndex(0x372) << 12 | (id & 0xFFF); else top byte = compileIndex(0x370). Primary hook point for an FD branch.
- 0x2F9B00 region: second, inlined copy of the same light/full conversion on a record at +0x2A8 (record header formID while reading). Must be hooked too.
- Light index written at 0x2E6EC0 / 0x2E6EF3 (loader assigns smallFileCompileIndex) and copied at 0x2F9FAD/0x2F9FB7; read at 0x240920. Full compileIndex assignment to be traced near 0x2E6E00.
- Whole-.text sweep: 0xFE000000 appears 8x (2 are the conversions above; 4 are `and` masks at 0x20EFEEA-0x2162693 and 2 `or` at 0x21B438E/0x21B4656 still to classify). Light index field read/written at 8 sites.
- OPEN RISK: 0x4CA8C9 and 0x4CAA18 (inside function 0x3C9DA0) already build FD-prefixed 32-bit keys = FD | packed(gridX,gridY) << 14 | (value & 0x3FFF) and pass them to 0x21AD560 (lock-guarded, global-flag-gated consumer; not yet identified). Must prove these keys never meet form IDs (or pick another prefix) before FD is used for plugins.
