# Coyote Tobacco Chew

## Verified checkpoint - 2026-12-01 (supersedes every earlier checkpoint)

Build: native/build/ae240-development/coyotetobaccochew.dll, 33,792 B, SHA256 8BA077579A13CE645BBF9A0F315ED9D7057BF949D25181CA492184E79A7F0ACD (reproducible). Zipped to outputs: F:\Claude\Claude outputs\Coyote Tobacco Chew\Coyote Tobacco Chew 1.0.0.zip, SHA256 2C8524D0DC02DF54BECD5CD89ECAD160AB31C485512CB6158A33614124F81737, with Tester notes.txt beside it. Never loaded in a game.

Coverage: AE221/AE240 every module; NG984 InWaterPickup, LaserMusketNeverEnding, QuestMarkerLimitFix; OG163 InWaterPickup only. RecordFixes AE only. Details: research/OG-NG-PORT-2026-12-01.md.

Self-review changes: every switch now defaults to 0, RecordFixes included (they are unvalidated in game; planned defaults stay in build/record-fixes-plan.json). Removed the empty PowerArmorThirdPersonAiming scaffold. Stripped comments from source and tests. RecordFixes gated to AE layouts. The log resets each launch with a banner naming the runtime. The build script runs on Windows and writes a comment-free INI.

Tests: 12,240 water mutations, 369 quest-marker mutations, 14 quest-marker, 16 water and 17 laser mock scenarios, 8 runtime site-table cases, 42 record-engine cases, 11 batch-3 cases, PE audit, FOMOD Validator (green, 0 rows), Vortex XML, seq audit. All synthetic.

Open: game tests on all four runtimes; OG Laser/quest-marker RE; NG/OG record layouts; EQUP MiddleHand fix (research/XEDIT-LOG-ENGINE-CANDIDATES-2026-12-01.md); request register questions (research/REQUESTED-FEATURES-REGISTER-2026-12-01.md).

Author: kcissicknasty. Started 2026-10-18. Target output: `F4SE/Plugins/coyotetobaccochew.dll`.

## KC's scope

- Complement Addictol, with independent engine fixes and permitted native ports of existing ESP/Papyrus fixes.
- Search player reports including “and this bug still hasn't been fixed”, identify the specific failure, then search for existing fixes before accepting it.
- If an existing fix has no native DLL version, inspect its permissions. Include a native port when the grant covers it; preserve original credit and any third-party conditions.
- Target OG, NG and AE. The intended validation matrix begins with 1.10.163, 1.10.984, 1.11.221 and KC's 1.11.240. Unknown versions require verified relocations and layouts; no blanket claim about future versions.
- Ship `coyotetobaccochew.ini` beside the DLL with a master enable switch and an independent switch for each implemented module. Experimental/unvalidated fixes default off. Report enabled, disabled, already-fixed and incompatible outcomes in the log. Settings apply at game startup unless a future module explicitly supports safe reload.
- Necessity may supply fixes, but do not remove its shipped fixes until the native replacement is implemented, validated and delivered. Search all suite mods for overlap. Provide a combined compatibility patch if multiple suite mods need one.
- No comments inside scripts, no cheat/test content in releases, no new player requirement or download without KC's approval, no version change until KC directs it.

## Actual state

## Verified checkpoint — 2026-10-19

Current Coyote development DLL: `native/build/ae240-development/coyotetobaccochew.dll`, 12,800 bytes, SHA256 `c9f2b00dc107aa796c6ac8275e2bbc615c412cbc7adcd4d00208d3cad6643a0a`. Two compiled, default-off modules: InWaterPickup (AE221/AE240) and LaserMusketNeverEnding (AE240 only). No OG/NG support, game test, installation, release, performance module or plugin-limit expansion. Historical water-only/prototype-only statements below describe earlier builds and are superseded by this checkpoint.

Latest verification: 12,240 water signature mutations, 16 water mock-memory scenarios, 17 integrated laser mock-memory scenarios, Windows loader/metadata checks and PE audit passed. Separate laser evidence: 23 compiled trampoline callback cases (including production cached-handle capture), 19 Windows memory-page cases, 4,108 synthetic x64 thunk executions and 14 commit scenarios. These are synthetic tests, not game validation. F4SE handle is captured during Load and reused for later pool allocation; no late GetPluginHandle call. Laser errors distinguish failed protection restoration and unverified rollback flush from a clean skip.

Credits: psydel, F4SE Team, Nukem9. Both switches remain 0. Preserve `native/build/water-only-verified-backup`. Do not remove Necessity/CCCCC workarounds. Addictol compatibility still requires hook/behavior and isolated-game validation. CommonLib poison source remains separate and uncompiled.

Latest supplied AGENTS instructions require explicit per-file download approval (name/source/size); older blanket-download notes are superseded. No new downloads for this build.



KC expanded scope on 2026-10-19 to include performance alongside fixes. Prefer independently researched improvements without third-party assets. Existing credited open-source adaptations retain their credits. Admit performance modules only with a demonstrated bottleneck, exact Addictol hook/behavior overlap review, bounded invalidation/lifetime behavior, and repeatable before/after game measurements. Synthetic policy tests do not establish FPS or loading gains. No gameplay/balance changes are implied.

Latest AGENTS require explicit per-file download approval with source and size. New player requirements also need approval. Never run downloaded executables.

## First implementation gates

1. Validate the completed cleanup inventory for an existing usable compiler and current native SDK before proposing downloads.
2. Reproduce candidate bugs independently with Addictol active. Audit its current source coverage rather than relying only on module names.
3. Establish a working, approved toolchain and runtime resolution strategy. Keep SDK downloads and player requirements separate.
4. Build one real module at a time, with exact enable/skip diagnostics, validated patch sites and conflict detection. An unresolved site must disable that module safely.
5. Verify that existing Necessity/UFO4P fixes are recognized and never applied twice. Removing an ESP workaround is a release migration, not part of cleanup.

## Existing resources

- Addictol reference: https://www.nexusmods.com/fallout4/mods/84214
- Addictol source reference: https://github.com/Dear-Modding-FO4/Addictol
- Necessity: https://www.nexusmods.com/fallout4/mods/97677
- Existing Necessity working files: `D:\Claude\necessity` and `D:\Claude\necessity-build-kit`.
- Runtime databases already on disk: `D:\Claude\F4SE\Plugins`. Their presence does not authorize redistribution or a new player requirement.
- Permission history: `D:\Claude\Links for Claude to put to use.txt`, `D:\Claude\permissions`, local `fallout-4-modding\references\permissions.md`.

## Suite integration

KC 2026-10-18: Coyote belongs to the SICKnasty Suite modding session as a project built alongside the suite. Register it in the session handoff now as in development; add its finished, validated package to the suite build/release queue when ready. Do not mark the project finished merely because research or source files exist.

## Build breakthrough — latest state supersedes earlier blocker
The separate engine-only minimal target now compiles with existing installed LLVM20.1.8 and no new downloads/requirements. See HANDOFF.md and native/BUILD-STATUS.md. AE240 development DLL contains only water-pickup, disabled by default.12,240 native signature mutation tests plus mock Windows/F4SE tests passed; no game test, install or release. The broader CommonLib draft is still uncompiled. KC supplied full Necessity/CCCCC audit pools; the latest scope includes fixes and performance. Continue GLOSS, EAGLE and CODEX alongside Coyote, including post-limit Claude instructions.

## Native-port intake rule — KC 2026-10-19

Research fixes and performance improvements regardless of original format: ESP/ESM/ESL records, Papyrus scripts, INI workarounds, assets and existing native plugins. An ESP-only or script-only implementation does not exclude it from coyotetobaccochew.dll. For each candidate, identify the root behavior, existing implementation and permissions; assess whether a native change can preserve intent while improving cost, compatibility or reliability without copying assets. Record data ownership, initialization timing, save/load behavior, installed-content guards, conflict detection and measurable acceptance criteria. Do not force asset corrections into a DLL or call a speculative native replacement an improvement. Preserve third-party credit for adapted work; independently derived implementations need their own evidence. Keep existing project fixes until native replacements and migration are validated. The output filename remains coyotetobaccochew.dll.
