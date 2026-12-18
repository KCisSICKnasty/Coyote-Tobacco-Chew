# Native build status

## Checkpoint - 2026-12-12b, overflow module removed (supersedes the same-day entry)

Build: `native/build/ae240-development/coyotetobaccochew.dll`, 33,792 B, SHA256 `8BA077579A13CE645BBF9A0F315ED9D7057BF949D25181CA492184E79A7F0ACD`. This is byte-identical to the 2026-12-01 delivery build: removing the module changed nothing else in the binary, and the build is reproducible. Not zipped, not installed, never loaded in a game.

KC rejected runtime light promotion on 2026-12-12: Coyote does not ESL-ify plugins. The LightPromotion module is gone from `native/minimal/plugin.cpp` (pre-removal copy at `native/minimal/plugin.cpp.bak-2026-12-12-lightpromotion`), and `[LightPromotion]` is gone from `native/coyotetobaccochew.ini` and from the INI that `build_minimal.py` generates. The F4SE trampoline registration it added at Load was removed with it. No flag bit is ever written to another plugin, and no plugin file is read for promotion.

Tests after removal: 12,240 water signature mutations, 369 quest-marker mutations, 14 quest-marker mock cases, 16 water mock cases, 17 laser mock cases, 8 runtime site-table cases, 42 record-engine cases, 11 batch-3 cases, PE audit. All pass; all synthetic.

Kept for diagnosis only, not compiled and not shipped: `tools/lightplan.py` (ESL-admission oracle), `native/tests/test_lightplan.py`, `tools/CoyotePluginReport.ps1` (dependency-free plugins.txt report), `tools/loadorder_audit.py`. They report what a plugin would need to become light; nothing acts on the result. They belong with Plugins Dubbed ESL if KC wants that work continued.

Real load order, measured 2026-12-12 against `D:\SICKnasty Suite` profile `Default` (read-only): 2,601 active, 2,300 already light, 301 full, 47 over the 254 ceiling. 23 of the 301 pass the light rules as written; 133 more need FormID compaction first; 145 can never be light (85 add CELL records, 42 are masters, 9 add more than 4,094 records, 9 lack spare local IDs). Full output: `research/LOADORDER-AUDIT-2026-12-12.txt`; reasoning: section 8 of `research/FULL-PLUGIN-LIMIT-VERDICT-2026-12-12.md`. These counts are now only a description of the problem, not a Coyote feature.

## Previous checkpoint - 2026-12-01

Build: native/build/ae240-development/coyotetobaccochew.dll, 33,792 B, SHA256 8BA077579A13CE645BBF9A0F315ED9D7057BF949D25181CA492184E79A7F0ACD (reproducible). Zipped to outputs: F:\Claude\Claude outputs\Coyote Tobacco Chew\Coyote Tobacco Chew 1.0.0.zip, SHA256 2C8524D0DC02DF54BECD5CD89ECAD160AB31C485512CB6158A33614124F81737, with Tester notes.txt beside it. Never loaded in a game.

Coverage: AE221/AE240 every module; NG984 InWaterPickup, LaserMusketNeverEnding, QuestMarkerLimitFix; OG163 InWaterPickup only. RecordFixes AE only. Details: research/OG-NG-PORT-2026-12-01.md.

Self-review changes: every switch now defaults to 0, RecordFixes included (they are unvalidated in game; planned defaults stay in build/record-fixes-plan.json). Removed the empty PowerArmorThirdPersonAiming scaffold. Stripped comments from source and tests. RecordFixes gated to AE layouts. The log resets each launch with a banner naming the runtime. The build script runs on Windows and writes a comment-free INI.

Tests: 12,240 water mutations, 369 quest-marker mutations, 14 quest-marker, 16 water and 17 laser mock scenarios, 8 runtime site-table cases, 42 record-engine cases, 11 batch-3 cases, PE audit, FOMOD Validator (green, 0 rows), Vortex XML, seq audit. All synthetic.

Open: game tests on all four runtimes; OG Laser/quest-marker RE; NG/OG record layouts; EQUP MiddleHand fix (research/XEDIT-LOG-ENGINE-CANDIDATES-2026-12-01.md); request register questions (research/REQUESTED-FEATURES-REGISTER-2026-12-01.md).

## Verified checkpoint — 2026-10-19

Current Coyote development DLL: `native/build/ae240-development/coyotetobaccochew.dll`, 12,800 bytes, SHA256 `c9f2b00dc107aa796c6ac8275e2bbc615c412cbc7adcd4d00208d3cad6643a0a`. Two compiled, default-off modules: InWaterPickup (AE221/AE240) and LaserMusketNeverEnding (AE240 only). No OG/NG support, game test, installation, release, performance module or plugin-limit expansion. Historical water-only/prototype-only statements below describe earlier builds and are superseded by this checkpoint.

Latest verification: 12,240 water signature mutations, 16 water mock-memory scenarios, 17 integrated laser mock-memory scenarios, Windows loader/metadata checks and PE audit passed. Separate laser evidence: 23 compiled trampoline callback cases (including production cached-handle capture), 19 Windows memory-page cases, 4,108 synthetic x64 thunk executions and 14 commit scenarios. These are synthetic tests, not game validation. F4SE handle is captured during Load and reused for later pool allocation; no late GetPluginHandle call. Laser errors distinguish failed protection restoration and unverified rollback flush from a clean skip.

Credits: psydel, F4SE Team, Nukem9. Both switches remain 0. Preserve `native/build/water-only-verified-backup`. Do not remove Necessity/CCCCC workarounds. Addictol compatibility still requires hook/behavior and isolated-game validation. CommonLib poison source remains separate and uncompiled.

Latest supplied AGENTS instructions require explicit per-file download approval (name/source/size); older blanket-download notes are superseded. No new downloads for this build.

Compiled development target: minimal/plugin.cpp + minimal/abi.h. Builds through build_minimal.py with existing hash-pinned LLVM20.1.8. No downloads or new runtime requirements. No CommonLib or C++ runtime imports; OS imports only. The prior complete-toolchain blocker still applies to the separate CommonLib poison draft, not this engine-only target.

ABI sources inspected: existing F4SE PluginAPI.h and f4se_version.h at D:\Claude\F4SE-Vibe\game-exe\OG executable\F4SELoader\OG\src\f4se; modern version metadata confirmed against the explicitly approved psydel source95150. Original code credit:kcissicknasty; original water-pickup fix:psydel, F4SE Team, Nukem9. No Addictol source copied.

Windows declarations checked against Microsoft primary documentation:
https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-memory_basic_information
https://learn.microsoft.com/en-us/windows/win32/api/psapi/nf-psapi-getmoduleinformation
https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-virtualquery

The minimal target avoids CRT initialization (/noentry) and uses only statically initialized storage, no allocations, exceptions or C++ library. Security cookie disabled because no CRT is linked; large buffers are static and explicit length checks bound path construction. ASLR, high-entropy VA and DEP are enabled. This design deserves native self-review before release, not a general recommendation to disable compiler protection.

Current limitations: AE221/AE240 only, one optional module, no game test/live write-path test. F4SE PostPostLoad runs the patch decision once, after initial plugin load/PostLoad handlers. Full24-byte checks reject conflicting/unknown code; standalone original detected; already-zero displacement recognized. InWaterPickup=0 until validation. Logs reside beside the DLL for this development target. No player package created.

Latest DLL SHA256:def32a6a8057e52c907dbd0d7e7b067a70e42e762c646844fb49af79bbf8ca2c;7,168bytes. AE221 site0xC80CC2 verified in hashed221 PE, unique24-byte signature and matching control-flow context. Runtime selector keeps AE240 at0xC81052.12,240 native signature cases and16 mocked memory scenarios passed, including221 patch/conflict cases that leave240 site untouched. Build output folder name ae240-development is historical; metadata admits221 and240 only. No game tests or installation.
