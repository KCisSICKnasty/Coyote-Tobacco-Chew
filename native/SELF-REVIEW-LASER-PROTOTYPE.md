# Laser hook planner prototype — 2026-10-19

## Verified checkpoint — 2026-10-19

Current Coyote development DLL: `native/build/ae240-development/coyotetobaccochew.dll`, 12,800 bytes, SHA256 `c9f2b00dc107aa796c6ac8275e2bbc615c412cbc7adcd4d00208d3cad6643a0a`. Two compiled, default-off modules: InWaterPickup (AE221/AE240) and LaserMusketNeverEnding (AE240 only). No OG/NG support, game test, installation, release, performance module or plugin-limit expansion. Historical water-only/prototype-only statements below describe earlier builds and are superseded by this checkpoint.

Latest verification: 12,240 water signature mutations, 16 water mock-memory scenarios, 17 integrated laser mock-memory scenarios, Windows loader/metadata checks and PE audit passed. Separate laser evidence: 23 compiled trampoline callback cases (including production cached-handle capture), 19 Windows memory-page cases, 4,108 synthetic x64 thunk executions and 14 commit scenarios. These are synthetic tests, not game validation. F4SE handle is captured during Load and reused for later pool allocation; no late GetPluginHandle call. Laser errors distinguish failed protection restoration and unverified rollback flush from a clean skip.

Credits: psydel, F4SE Team, Nukem9. Both switches remain 0. Preserve `native/build/water-only-verified-backup`. Do not remove Necessity/CCCCC workarounds. Addictol compatibility still requires hook/behavior and isolated-game validation. CommonLib poison source remains separate and uncompiled.

Latest supplied AGENTS instructions require explicit per-file download approval (name/source/size); older blanket-download notes are superseded. No new downloads for this build.

Original fix psydel; F4SE Team; Nukem9. Planner/test code kcissicknasty. Source permission evidence remains source-mods/87257/local-source and research/laser-musket-local-source.json.

Separate prototypes/build/laser-plan-tests.dll compiled with the existing hash-verified LLVM toolchain. No production module added. Exact32-byte AE240 code signature and image/range/overflow gates; full35-byte thunk, seven-byte branch and pointer-slot bytes are generated in output buffers only.8,160 mutated signatures rejected; five signed-displacement boundary cases and12other invalid-input cases passed. Rejected plans leave the caller output unchanged. Generated thunk prefix matches the earlier35-byte thunk that passed4,108 synthetic Windows executions. See research/laser-plan-test.json.

Before integration: validate standalone original detection, F4SE trampoline interface/version and allocation provenance/protection, non-overlapping buffers, pointer-slot setup before branch commit, race/conflict rechecks, page protection/cache flush/failure behavior, exact Addictol runtime hook disjointness and in-game NeverEnding ammo accounting. Planner admits AE240 only; no guessed221/OG/NG offset. Production DLL still contains only default-off AE221/AE240 water pickup. No game/profile/saves changed.


Continuation: a separate callback-based Commit prototype now stages thunk/pointer data before patching and rejects overlapping/image buffers. Fourteen synthetic scenarios cover apply, invalid memory contracts, pool flush failure, write-protection failure, changed code after protection, patch flush rollback, recoverable/permanent restore failures, signature conflict, null callbacks and unsupported runtime. All passed; non-applied scenarios preserve the original site except the deliberately injected external mutation. It does not provide real Windows validation/allocation callbacks or prove concurrent patch safety. See prototypes/laser_commit.h and research/laser-plan-test.json. No production module integrated.
