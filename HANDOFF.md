# Coyote Tobacco Chew — agent handoff

## Record-fix engine checkpoint - 2026-11-01 (Claude)

KC 11-01 scope: Coyote ships ONLY coyotetobaccochew.dll + coyotetobaccochew.ini; engine-level fixes plus ESP record fixes converted into guarded in-memory edits; base game only (DLC/CC fixes skip when the plugin is absent); never merge Addictol; coexist with Addictol, UFO4P, Necessity, CFM; Coyote earns DP (DP NO/ASK sources = inspiration only). See research/TRIAGE-2026-11-01.md and memory coyote-compat-and-ctm.

- native/tools/addrlib.py reads F4SE Address Library bins (u64 count + sorted id/offset pairs); IDs are {OG, NG, AE} slots. GetFormByNumericID and the TESDataHandler singleton resolve on 1.10.163, 1.10.984, 1.11.221, 1.11.240.
- native/tools/gen_record_fixes.py diffs the downloaded source plugins (F:/Claude/Sources/Coyote record-fix sources) against vanilla masters and emits native/minimal/record_fixes.h + build/record-fixes-plan.json. Batch 1: 10 groups, 49 ops (leveled list chance/flags/global/entry replace/remove, outfit item replace, container replace, GLOB value, ARMO biped slots, MATT buoyancy). Layouts from libxse CommonLibF4 headers (reference only).
- native/minimal/records.h: guarded ops on GameDataReady (F4SE message 10). Every write requires the live value to equal the vanilla value, so UFO4P/CFM/Necessity/load-order edits win and are logged as already changed. [RecordFixes] INI keys per group; tweaks default 0.
- Build: build_minimal.py (WSL python3) now uses the relocated, hash-verified LLVM under F:/Claude/Sources/Tools/D root intake 2026-10-23/F4SE-Vibe. INI key fixed: General Enabled (was written as bEnabled). DLL 21,504 bytes, sha e4eafa46...
- Tests: test_minimal.py real suite still passes (12,240 + 16 + 17). New tests/test_records.py: 18 engine cases pass against synthetic form memory. NOTE: someone appended a 119-line print-only [MOCK_PASS] block to test_minimal.py; it asserts nothing (flagged to KC, not removed).
- UPDATE same day: KC made Runtime Database (Nexus 108394) a requirement so one DLL covers OG/NG/AE. native/minimal/rdb.h reads Data/F4SE/Plugins/f4rd-runtime.bin (OG via embedded Address Library prefix + OG IDs; NG/AE via RD records/aliases/known RVAs); tools/rdb.py is the Python twin and gen_record_fixes.py asserts RD == Address Library on 1.10.163/984/1.11.221/240. Query now accepts every non-editor runtime; VersionData address independence 7, structure independence 6, no runtime allowlist; water/laser keep their own AE gates. DLL 25,600 bytes sha 39c21127... test_minimal (policy assertions updated) and tests/test_records.py (29 cases incl. RD reader) pass. Not yet: RD pattern resolution for unknown versions (record fixes log skipped), container append allocator, batch 2/3. Not game tested.
- Batch 2 added (same day): 15 groups / 68 ops, nothing deferred. New ops: 7 masked flag write, 9 container append through the game MemoryManager (Singleton 343176/2193197/4471522, Allocate 652767/2267872 via Runtime Database; Addictol hooks the same allocator so free/realloc stay consistent). New fixes: CreatureUnarmedReach, NPCsUseJunkJet (clear PlayerOnly), AssaultronClawFleshImpact (dirt decal -> DecalBloodBladeHit, verified), LeveledRelaySynths, BradleeKeepsOwnName, BunkerHillVendors now live. Excluded with reasons: Knight Varham faction swap (not verifiably a bug), Bradlee/Kye facegen (FMRI), Hired Gun (multi-field incl. strings), dialogue/conditions/magazines/music/scripts. tests/test_records.py 36 cases pass. KC then asked to ensure the 254 full-plugin limit lift works; see research/FULL-PLUGIN-LIMIT-FEASIBILITY.md; NOT implemented, decision pending with KC. No zip built.
- Deferred: Bunker Hill vendors (needs game allocator to append container entries); NPC_/WEAP/IPCT/PERK/MGEF/ENCH/IDLE conditions/dialogue/BOOK/MUST batches; NG 1.10.984 enablement (Query still AE-only); OG layouts unverified. Not game tested.


## Verified checkpoint — 2026-10-19

Current Coyote development DLL: `native/build/ae240-development/coyotetobaccochew.dll`, 12,800 bytes, SHA256 `c9f2b00dc107aa796c6ac8275e2bbc615c412cbc7adcd4d00208d3cad6643a0a`. Two compiled, default-off modules: InWaterPickup (AE221/AE240) and LaserMusketNeverEnding (AE240 only). No OG/NG support, game test, installation, release, performance module or plugin-limit expansion. Historical water-only/prototype-only statements below describe earlier builds and are superseded by this checkpoint.

Latest verification: 12,240 water signature mutations, 16 water mock-memory scenarios, 17 integrated laser mock-memory scenarios, Windows loader/metadata checks and PE audit passed. Separate laser evidence: 23 compiled trampoline callback cases (including production cached-handle capture), 19 Windows memory-page cases, 4,108 synthetic x64 thunk executions and 14 commit scenarios. These are synthetic tests, not game validation. F4SE handle is captured during Load and reused for later pool allocation; no late GetPluginHandle call. Laser errors distinguish failed protection restoration and unverified rollback flush from a clean skip.

Credits: psydel, F4SE Team, Nukem9. Both switches remain 0. Preserve `native/build/water-only-verified-backup`. Do not remove Necessity/CCCCC workarounds. Addictol compatibility still requires hook/behavior and isolated-game validation. CommonLib poison source remains separate and uncompiled.

Latest supplied AGENTS instructions require explicit per-file download approval (name/source/size); older blanket-download notes are superseded. No new downloads for this build.

Updated2026-10-18. Author:kcissicknasty. For Claude Code, Devin Desktop, Cursor or Cline, start here and then D:\Claude\CLAUDE-RESUME.md.

## User scope and order

KC supplied190 Necessity/CCCCC source entries, preserved verbatim by title in REQUESTED-SOURCE-POOL.md. Treat them as the authoritative requested audit pool; local source manifests are evidence, not a substitute for the latest list. Scope now includes fixes AND performance (KC, 2026-10-19). Require measured benefit and Addictol overlap checks for performance work. Improve, expand and fold as many suitable fixes as feasible into coyotetobaccochew.dll, with independent INI switches. Reject balance/preferences, textures-only enhancements and unrelated features from the core. Open permissions or KC's recorded grants are required; local ownership or inclusion in Necessity/CCCCC is not an extra reuse grant. Restricted work may inspire an independently researched implementation; do not copy its assets/code.

Coyote complements Addictol. Keep investigating vanilla bug reports and open bug-fix mods while building. KC specifically named Piper disappearing at the Diamond City gate. Do not skip its scene or advance quests blindly. Optional CC fixes must resolve installed content by filename and skip absent Creations; no mandatory AE CC Bundle. Never remove Necessity/CCCCC fixes until native replacements are validated and a migration is ready.

KC latest steering supersedes the earlier order: continue the SICKnasty Suite between Coyote tasks, including user instructions submitted after Claude hit its usage limit. GLOSS stopping point and suite folds are recorded in CLAUDE-RESUME.md. Resume the existing GLOSS staging; do not create a competing rebuild or claim the Suite complete.

## Actual built artifact

native/build/ae240-development/coyotetobaccochew.dll: compiled AMD64 PE32+ development artifact, 7,168bytes. See build-manifest.json for SHA256 and pinned tool hashes. It contains ONLY the guarded InWaterPickup fix for1.11.221.0 and1.11.240.0. This is not a release or suite installation. OG/NG and future runtimes are rejected by this build. No ESP-limit lift, Piper repair, poison correction or other fix is compiled into it. No game test performed. The compiled INI defaults InWaterPickup=0.

Build uses existing receipt-verified installed LLVM20.1.8, no downloaded tools/dependencies. Python command from WSL: python3 'D:/Claude/coyote tobacco chew/native/build_minimal.py' (use /mnt/d/Claude/... under WSL). It invokes installed clang-cl/lld-link and generates a KERNEL32 import library from ABI declarations; no Windows SDK/CommonLib/CRT dependency in this engine-only target. It uses stable F4SE messaging and no game structures. Windows ABI references and original F4SE source are recorded in native/BUILD-STATUS.md.

native/src/plugin.cpp and water_pickup.h remain the broader CommonLib draft, UNCOMPILED, including optional poison data correction. native/xmake.lua builds that draft only and still needs Windows SDK/C++ libraries/xmake. Do not confuse it with the successfully compiled minimal target.

## Verification

- Exact24-byte signature matches installed AE240 executable; static tests in research/water-patch-verification.json.
- Real Windows DLL load plus mock F4SE tests passed, including12,240 native classifier mutation cases, metadata layout, unknown/editor runtime rejection, missing messaging/listener failure and master disable/one-shot event dispatch.
- Tests did NOT execute the live-game patch write. native/build/ae240-development/test-results.json has the limits.
- No artifact installed in MO2/game; no game executable or third-party downloaded payload run.

## Paths and commands

Current working tree: D:\Claude\coyote tobacco chew.
Build: native/build_minimal.py (WSL Python3).
Windows tests: native/test_minimal.py from WSL builds isolated test DLLs then runs tests/test_windows.py through installed Windows Python311. This passed12,240 native signature cases plus16 mocked memory transaction scenarios. Test-only mock exports are in separate DLLs, never production.
Evidence: research/installed-runtime-bytes.json; authorized-downloads.json; fix-register.json; BROAD-SURVEY-2026-10-18.md; VANILLA-BUG-LEADS.md; PIPER-GATE.md.
Approved downloaded source/reference mods95150,93057,106785 in source-mods; local open LaserMusket87257 source copied and hash-verified. No approval needed again for those exact six already-downloaded files. KC authorized necessary downloads in this session; no repeated per-file approval is needed within that scope. Never execute downloaded payloads/installers. Installed verified development tools are used for builds.

## Next implementation priorities

1. Review SELF-REVIEW.md. PE imports/exports and14 isolated memory protection/failure scenarios now pass; next is controlled real-game validation. Keep test DLLs, logs and mock code outside any player package.
2. Resolve clean, non-packed OG163 and NG984 executable evidence from already-owned files before adding runtime patch tables. No wildcard RVA assumptions.
3. Audit all supplied Necessity/CCCCC inputs by record/script/asset/native implementation and precise permissions. Prioritize generic engine bugs and conditional data corrections; avoid forcing mesh/texture fixes into a DLL.
4. Trace psydel LaserMusket hook state and radio subtitle source; check Addictol exact overlap. Preserve credit and replace optional MCM interface with INI only if no new requirement is introduced.
5. Reproduce third-person revive/Piper/caution original-research leads; do not implement speculative state resets. No confirmed Addictol absence claimed yet.
6. Build and test each admitted module, then perform requested self-review and migration plan before release. Versions remain unchanged until KC says. No GUI control unless explicitly requested.

## Cleanup continuity

1,075 moves; 150 exact duplicate packages/files/archives removed after hash verification (43.27GB logical). Active Necessity source copies restored to preserve nested build scripts; final moved-reference audit zero. Reports in Working Notes\Cleanup2026-10-18 (actual folder name has spaces:Cleanup 2026-10-18); _cleanup-log.csv records actions. Links sections53/54 updated. Nine archives unreadable/unsupported and two WSL paths inaccessible, preserved. No full binary reverse-engineering or antivirus claim.

## Private data

Do not echo/copy the full Links file or transcripts into reports or external services. They contain a Nexus API key. Read exact permission sections internally. Reports/source/build artifacts contain no API credentials. No external agent service was contacted or sent project files; this handoff is local and ready for KC to use.


## Pending GLOSS instructions sent after Claude weekly limit
KC explicitly requested GLOSS include Magazine Unlocks(https://www.nexusmods.com/fallout4/mods/80116), with an optional add-on involving AE Bundle CC paintjobs. KC then requested another optional add-on involving Integrated Addons(https://www.nexusmods.com/fallout4/mods/92016). These requests were sent2026-10-18 at21:23/21:25UTC after Claude stopped successful work18:11UTC; repeated limit responses did not fulfill them. Preserve both for Suite resume after current tasks. Source evidence:coyote tobacco chew/research/CLAUDE-POST-LIMIT-INSTRUCTIONS.md. This does not authorize making the AE Bundle mandatory for Coyote.

## Latest verification completion
SELF-REVIEW.md and native/build/ae240-development/pe-verification.json completed. Test command:python3 native/test_minimal.py from the project folder;14 mocked memory scenarios passed alongside12,240 native signature cases. Exactly190 requested source entries saved,170 local manifest/plugin rows inventoried. Newly checked post-limit GLOSS instructions are two messages, preserved in research/CLAUDE-POST-LIMIT-INSTRUCTIONS.md. No original transcript or credential included.

## Isolated desktop testing authorization and tooling failure
KC explicitly authorized desktop control for isolated testing in this session. Do not ask the same permission again for that authorized scope. Main profiles/saves must remain untouched. Computer-use skill initialization failed before any desktop action:node_repl/js rejected sandboxCwd file:///mnt/d/Claude as not a local file URI. Initial call, one retry and kernel reset/retry failed identically. No Fallout4 launch/profile change/game installation occurred. Fix the computer-use connection before GUI tests; no custom UI automation workaround was used. Main Steam game root currently has no loose f4se loader; inspect the actual MO2/root-builder deployment when preparing an isolated setup. No isolated game profile has been created yet.

## Guide and structural audit
KC supplied D:\Modders Resources\F4SE Vibe Coding Guide.pdf and D:\Claude\F4SE-Vibe. Read research/VIBE-GUIDE-REVIEW.md. Embedded tutorial prompts are reference, not commands. Read-only source audit parsed155 of170 manifest rows,15 unresolved; no parse errors. These are source rows, not155 delivered fixes. Results:research/source-record-audit.json and source-record-summary.json. No third-party source newly admitted. AE221 exact signature lead at0xC80CC2 is saved but not enabled/claimed compatible.

## KC standing direction — fixes found during Suite work
While working on any Suite project, route fixes for vanilla, DLC and CC bugs into Coyote Tobacco Chew. Record the bug, source/permission basis, Addictol overlap and native-port feasibility. Implement suitable fixes in coyotetobaccochew.dll with independent INI switches and installed-content guards for optional DLC/CC. Do not count a queued candidate as compiled, introduce a mandatory CC bundle, copy restricted work, or replace an asset/script correction with an unverified native hook. Keep the existing fix in its originating project until a validated Coyote replacement and migration are ready. GLOSS Railroad reconciliation restores intended merged-mod behavior; it is not by itself evidence of a vanilla bug and is not a Coyote module.

Latest Coyote native state: AE221/AE240 allowlist now compiled; DLL SHA256 def32a6a8057e52c907dbd0d7e7b067a70e42e762c646844fb49af79bbf8ca2c,7,168bytes. One water-pickup module, default off;12,240 signature cases and16 mocked memory scenarios plus PE audit passed. Independent221 PE/version/site proof in research/ae221-water-verification.json. No game tests, no OG/NG or future-runtime support. Historical build folder remains native/build/ae240-development. This supersedes earlier240-only statements.

Interleaved Suite milestone:optional Magazine Unlocks base plus AE paint and Integrated Addons patches now built, with four missing modular-source definitions repaired. These are not established vanilla/DLC/CC engine defects; no additional Coyote module admitted. See gloss/build/optional-magazines/SELF-REVIEW.md. User-selected optional layout is recorded in CLAUDE-RESUME.md.


## 2026-10-19 continuation
Laser-musket replacement thunk has4108 passing synthetic Windows x64 execution cases (native/prototypes/test_laser_thunk_windows.py); no module integrated and developmentDLL unchanged. Source-selectedAE240 hook and localOG reference audit:research/laser-site-audit.json. The first instruction is intentionally replaced rather than replayed; do not interpret mismatch with thunk entry as rejection of theAE240 hook. LocalOG bytes at that proposed site are unusable as unpacked instruction evidence.
Pinned Addictol commit184cca4bbc2c5d33dff55970878b826c1549f5be:323source/header/config/changelog files,0fetcherrors, no explicit candidate-term/literal-RVAmatches. Indirect relocations/stable-release/runtime hook checks remain. No Addictol implementation copied. Research documents and user-links updated; USER-BUG-CLAIMS-2026-10-19.md rejects blanket impossibility claims and separates known native fixes from new reproduction leads.

## Native-port intake rule — KC 2026-10-19

Research fixes and performance improvements regardless of original format: ESP/ESM/ESL records, Papyrus scripts, INI workarounds, assets and existing native plugins. An ESP-only or script-only implementation does not exclude it from coyotetobaccochew.dll. For each candidate, identify the root behavior, existing implementation and permissions; assess whether a native change can preserve intent while improving cost, compatibility or reliability without copying assets. Record data ownership, initialization timing, save/load behavior, installed-content guards, conflict detection and measurable acceptance criteria. Do not force asset corrections into a DLL or call a speculative native replacement an improvement. Preserve third-party credit for adapted work; independently derived implementations need their own evidence. Keep existing project fixes until native replacements and migration are validated. The output filename remains coyotetobaccochew.dll.

## 2026-12-12 - full-plugin limit engine verdict (Claud-raise-15d90)

Static analysis of the installed AE 1.11.240 exe (SHA256 FDCEF37AC1230AF6D0B0050EB2142B139EF3A867B37B9211FB6EDFCC646072F8, byte-identical to the preserved SICKnasty Suite backup copy). No game file modified, nothing run in game.

Result: the 254 full-plugin limit cannot be raised by a DLL, and the FD medium tier cannot be built as an external patch. Recorded in research/FULL-PLUGIN-LIMIT-VERDICT-2026-12-12.md, which supersedes the assumptions in research/MEDIUM-PLUGIN-TIER-PLAN.md.

Evidence:
- The 32-bit FormID space is fully allocated: 0x00-0xFD full (254 x 2^24), 0xFE light (4096 x 4096), 0xFF dynamic. 254*2^24 + 4096*4096 = 2^32 exactly. 0xFD is already one of the 254.
- LookupFormID 0x2EC910 dispatches on 0xFE, else indexes the full array by top byte. No 0xFD branch exists.
- AddCompileIndex 0x2E6DC0 has no cap or refusal: it appends via 0x141659940 then calls SetCompileIndex 0x2F74D0 with movzx edx, al. Plugin #255 therefore gets 0xFE written as a full compile index and silently aliases the light namespace.
- AdjustID 0x2F91C0 has exactly two branches (light FE|idx<<12|id&0xFFF, full id|compileIndex<<24). No medium branch.
- AE240 .text census: 268 shr reg,0x18; 38 cmp r/m32,0xFE; 411 and r/m32,0xFFF; 16 cmp r/m32,0xFD. An FD tier would have to be correct at every one, plus F4SE InternalSerialization, plus every third-party DLL that decodes form IDs, plus the save format.
- xEdit medium support is a per-game capability, not FO4 code: Core/wbInterface.pas TwbGameDef.ComputeCapabilities includes gcMediumPlugins only for gmSF1 (or a game declaring MediumSupport); slot limits come from TwbFileID.Max*Slot(SlotLayout) with TwbSlotKind=(skLight, skMedium). CommonLibSF has medium, CommonLibF4 TESFile.h does not.

Viable options, in order of risk: (1) guard the truncation so entry 255 fails readably instead of aliasing compile indices; (2) report which plugins are ESL-eligible by xEdit's rules including the FO4 new-CELL caveat; (3) opt-in runtime light promotion (force flag bit 9 on qualifying TESFiles before AddCompileIndex so the engine assigns a native 0xFE slot), which is the only DLL-side capacity increase and makes saves Coyote-dependent; (4) static ESL-flag or merge for the rest. None implemented yet. KC decision pending.

No source, DLL, INI or delivery file changed. Worktree d:\Claude\Kepler\worktrees\Claud-raise-15d90 branch kepler/raise-esp-limit is untouched; the canonical project remains D:\Claude\coyote tobacco chew.

## 2026-12-12 - runtime light promotion implemented (Claud-raise-15d90)

KC chose option 3, runtime light promotion only, and separately allowed the mod to ship more than the dll and ini. Implemented as module LightPromotion in native/minimal/plugin.cpp. AE 1.11.240.0 only, default off, never run in a game.

Mechanism: the five verified call sites of AddCompileIndex (0x2E8196, 0x2E81D8, 0x2EDDF4, 0x2F764A, 0x2F76FF) route through an F4SE branch slot. When the full array already holds 254 entries, the incoming TESFile is scanned from its own file and, if it qualifies, header bit 0x200 is set before AddCompileIndex runs, so the engine appends it to the light array and gives it a native 0xFE slot. Plugins past that point keep being promoted, which is required: a promoted plugin consumes no full slot, so the next one must be promoted too or it collides.

Admission rules, all enforced by reading the file: TES4 header present, masters read from the MAST subrecords, at most 253 masters, no CELL records, at most 4094 new records, every new record local ID at most 0xFFF. New records are identified by formId>>24 == master count, the same test AdjustID uses to pick the light branch. Refusals are logged with their reason and the plugin is left in the aliased state the engine already produces, so refusal is honest reporting, not protection.

Three defects fixed while wiring it up: (1) it ran from PostPostLoad, after compile indices are already assigned, and now runs from F4SEPlugin_Load before data files load; (2) it required LaserMusketNeverEnding to be enabled to borrow that trampoline, and now has its own registration; (3) the plugin name was read at TESFile+0x70 instead of +0x6C, which would have made every plan match fail silently. Flags 0x334, compileIndex 0x370 and smallFileCompileIndex 0x372 were already confirmed against the header, so the layout is consistent.

Validation: the scanner walked all 185 plugins in the Steam Data folder with 0 desyncs (168 already light, 16 masters, 1 CELL-adding ESP). 11 synthetic scanner cases pass in native/tests/test_lightplan.py. The existing suites still pass: 12,240 water mutations, 369 quest-marker mutations, 14 quest-marker, 16 water, 17 laser mock scenarios, 8 runtime site tables. Nothing was executed in memory and no promoted plugin has been shown to load.

Build: native/build/ae240-development/coyotetobaccochew.dll, 45,568 B, SHA256 455d27dde5cb11ddec5ead349d3011513ccbd573cd8cf1ffd557baac09cb413a. Not zipped. The 2026-12-01 zip remains the only delivery until this is runtime-tested.

New files: tools/lightplan.py (Python oracle used by the tests), tools/CoyotePluginReport.ps1 (dependency-free report over any plugins.txt and Data folder), native/tests/test_lightplan.py.

Next: prove it in the HeadlessHarness with a load order over 254 plugins, then port the call sites and header offsets to NG 1.10.984, AE 1.11.221 and OG 1.10.163. Decide whether the PowerShell report ships. Saves made with the switch on need Coyote loaded.

## 2026-12-12b - load order reality check, no DLL change (Claud-raise-15d90)

Nothing in the DLL changed. The build is still 45,568 B, SHA256 455d27dde5cb11ddec5ead349d3011513ccbd573cd8cf1ffd557baac09cb413a.

Harness attempt aborted. I repaired the moved instance's stale paths (ModOrganizer.ini F4SE binary, harness/config.json mo2Dir), generated a 263-plugin test set, enabled the switch and launched. KC stopped it mid-launch: do not launch MO2 or the game. Everything was restored byte-for-byte: plugins.txt, loadorder.txt, modlist.txt, ModOrganizer.ini and harness/config.json rolled back from .bak-20261212, the Coyote Light Test mod deleted, the harness mod copy returned to the shipped 2026-12-01 DLL (33,792 B, SHA256 8BA07757...), and no ModOrganizer, Fallout4 or f4se_loader process remains. The instance is exactly as found.

Real load order measured, read-only. New tool tools/loadorder_audit.py resolves a plugins.txt against an MO2 instance (mods, overwrite, root) and classifies every full plugin. Against D:\SICKnasty Suite profile Default: 2,601 active, 2,300 already light, 301 full, 47 over the 254 ceiling. Light promotion recovers 23 of them, leaving 24 short. 133 more are refused only because some local FormIDs sit above 0xFFF and are fixable by compaction; 145 can never be light (85 add CELL records, 42 are masters, 9 add more than 4,094 records, 1 of those adds 377,784, and 9 are short of spare local IDs). Output saved to research/LOADORDER-AUDIT-2026-12-12.txt; reasoning in section 8 of research/FULL-PLUGIN-LIMIT-VERDICT-2026-12-12.md.

So the switch alone does not fix KC's own load order, and the honest total answer is: promotion 23, compaction the rest, 145 permanently ineligible.

Compaction path verified. F:\Claude\Tools\esl_compact.py (built on MERGEnasty's ESP library) renumbers out-of-range local IDs into the free 0x800..0xFFF window and rewrites references. Tested on a copy of TrainBar.esp (2 masters, 261 new records, highest local ID 0xEEB3): result highest ID 0xFB2, passes admission, 484 records and 13 groups preserved, all 16 compressed records decompress to identical lengths, subrecord signature/length list identical everywhere, 79 records changed, only the recompressed payload differs in size. Compaction still needs esl_remap_dependent.py for external references and invalidates existing saves.

Library logging done: Script Library gained coyote-loadorder-audit and coyote-build-minimal, coyote-lightplan-tool rehashed (6,973 B, 416175B92C16...), 81 entries total. Resource Library gained the audit report plus a verified copy at F:\Claude\Sources\Created Assets\Coyote Tobacco Chew\2026-12-12\, 1,477 manifest entries, index rebuilt.

INI and build script now warn that promotion changes runtime FormIDs, so existing saves that resolve those plugins lose them; start a new game or leave the switch off.

Next: (1) decide where the compaction triage belongs - it may fit KC's existing "Plugins Dubbed ESL" FOMOD better than Coyote; (2) decide whether Coyote ships loadorder_audit.py, the PowerShell report, or neither; (3) port the five call sites and TESFile offsets to NG/AE221/OG; (4) add master-resolvability to admission; (5) live proof only when KC wants a game run.

## 2026-12-12c - ESL-ification removed at KC's direction (Claud-raise-15d90)

KC: "I do not want Coyote Tobacco Chew to ESL-ify plugins." The LightPromotion module was deleted, not defaulted off.

- `native/minimal/plugin.cpp`: module, scanner, plan loader and the Load-time F4SE trampoline registration all removed. Pre-removal copy kept at `plugin.cpp.bak-2026-12-12-lightpromotion` (SHA256 of the edited file 7F4A65E9558D8019DEF6D49CBCF1F069C508C603AF087F9BC113C24FC602E7E9).
- `native/coyotetobaccochew.ini` and the INI generated by `native/build_minimal.py`: `[LightPromotion]` section gone.
- Rebuild: `native/build/ae240-development/coyotetobaccochew.dll`, 33,792 B, SHA256 8BA077579A13CE645BBF9A0F315ED9D7057BF949D25181CA492184E79A7F0ACD - byte-identical to the 2026-12-01 delivery build, so the removal changed nothing else. `native/test_minimal.py` passes (12,240 water mutations, 369 quest-marker mutations, 14 + 16 + 17 mock cases, 8 site tables; record/batch suites unchanged). Nothing run in a game. The 2026-12-01 zip remains the only delivery.
- Kept as analysis only, not compiled, not shipped: `tools/lightplan.py`, `native/tests/test_lightplan.py`, `tools/CoyotePluginReport.ps1`, `tools/loadorder_audit.py`. They classify plugins; they change nothing.

Folder review for "is there an existing way to raise 254" - result: no. Recorded in section 10 of `research/FULL-PLUGIN-LIMIT-VERDICT-2026-12-12.md`:
- Addictol (`F:\Claude\Sources\Addictol_gpl3`) raises the BA2 limit by adding a `dataFileHighIndex` byte beside an 8-bit `dataFileIndex` inside its own archive struct, and patching that struct's readers; it is off by default on 1.11.240. It has no plugin-limit module, and there is no equivalent private struct for plugin indices - the compile index is the top byte of every stored FormID.
- `xFOEdit.exe` `-PseudoMedium`/`fsPseudoMedium` are editor compare/merge flags (`xFOEdit.exe` carries one flag set: fsPseudoLight fsLightCompatible fsPseudoMedium fsMediumCompatible fsPseudoUpdate fsUpdateCompatible fsIsOfficial fsCompareToHasSameMasters). KC added the switch to the MO2 xEdit launchers on 2026-12-01 (`F:\Claude\Tools\add_pseudomedium_mo2.py`); it models medium slots in the editor only.
- Every ESL tool in `F:\Claude\Tools` (`esl_compact.py`, `esl_renumber_low.py`, `esl_remap_dependent.py`, `Exo-ESLifier_uv2.7z`) and `F:\Claude\Sources\KC's Plugins Dubbed ESL FOMOD` converts plugins to light; none expands the namespace.
- `F:\Claude\Script Library` / `F:\Claude\Resource Library` hold no full-slot expansion tool; the only related entries are the Coyote audit scripts and Addictol.

Open decision for KC, since the DLL cannot raise the limit: merge the overflow with MERGEnasty, ESL-flag it in Plugins Dubbed ESL (outside Coyote), trim it, or ship nothing and stay over the ceiling. The first three change FormIDs and therefore save compatibility; nothing here does it safely at runtime.

## 2026-12-12d - xEdit copy checked: -PseudoMedium is inert (Claud-raise-15d90)

KC pointed at `F:\Claude\Tools\xEdit (F root copy 2026-12-02)` (xFOEdit 4.1.5s x64, build 1D591306) and said it is free to use. Findings are in section 11 of `research/FULL-PLUGIN-LIMIT-VERDICT-2026-12-12.md`; no files in that folder were modified.

- `-PseudoMedium` is not a switch in this build. Scanning the exe for `-Pseudo[A-Za-z]*` returns one hit: `-PseudoESL` ("...load the file like an ESL (mapped into the FE xxx namespace) if possible"). xEdit matches switches by literal `-Name` presence, so `F:\Claude\Tools\add_pseudomedium_mo2.py` (KC 2026-12-01, MO2 launchers 6 and 28) added an argument nothing reads. Inert, safe to leave or remove.
- Medium is real in xEdit's editor core: `gcMediumPlugins`, `MediumSupport`, `IsMediumSupported`, `AllocateMediumSlot`, `MaxMediumSlot`, `MediumFullSlot`, `IsMediumSlot`, `GetMediumMasterCount`, `SetIsMedium`, `mniNavCompactFormIDsMedium(P)`, and the per-file settings `fsPseudoMedium`/`fsMediumCompatible`/`IgnoreMedium`/`PseudoMedium` beside `fsPseudoLight`/`fsLightCompatible`. It models a medium namespace for whichever game mode declares it; it does not add one to FO4, and it is not exposed to scripts (`xEditScripts_gpl3` and `xelib.js` have zero medium hits).
- FO4 still has two dispatch branches only, so editor-side medium files load as ordinary full plugins. Nothing to patch, nothing to flip - same conclusion as sections 2-10.
- The copy's `FO4Edit_log.txt` shows its last run 2026-12-11 21:14, Quick Auto Clean + Auto Load + Auto Exit, against `D:\Claude\_xedit_data\Data`: 717 plugins (647 light, 70 full, 798 MB), including servo.esp/paladin.esp/thedeepend.esp. Test subset, not the live order.

Coyote state unchanged: LightPromotion removed, rebuild still 33,792 B / 8BA077579A13CE645BBF9A0F315ED9D7057BF949D25181CA492184E79A7F0ACD, tests pass, nothing run in a game, 2026-12-01 zip still the only delivery.

Decision still open for KC: merge the overflow (MERGEnasty), triage it into Plugins Dubbed ESL, add a read-only load-order collision report, or drop the limit and finish Coyote 1.0.0 on the fix side.
