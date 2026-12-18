## Latest continuation — 2026-10-19

Radio policy prototype added separately: prototypes/radio_policy.h, test_radio_policy.cpp; 162 compiled native Linux cases passed. See research/radio-policy-test.json and RADIO-POLICY-REVIEW.md. No production integration or Windows/game test; production DLL hash unchanged.

# Native source draft

## Verified checkpoint — 2026-10-19

Current Coyote development DLL: `native/build/ae240-development/coyotetobaccochew.dll`, 12,800 bytes, SHA256 `c9f2b00dc107aa796c6ac8275e2bbc615c412cbc7adcd4d00208d3cad6643a0a`. Two compiled, default-off modules: InWaterPickup (AE221/AE240) and LaserMusketNeverEnding (AE240 only). No OG/NG support, game test, installation, release, performance module or plugin-limit expansion. Historical water-only/prototype-only statements below describe earlier builds and are superseded by this checkpoint.

Latest verification: 12,240 water signature mutations, 16 water mock-memory scenarios, 17 integrated laser mock-memory scenarios, Windows loader/metadata checks and PE audit passed. Separate laser evidence: 23 compiled trampoline callback cases (including production cached-handle capture), 19 Windows memory-page cases, 4,108 synthetic x64 thunk executions and 14 commit scenarios. These are synthetic tests, not game validation. F4SE handle is captured during Load and reused for later pool allocation; no late GetPluginHandle call. Laser errors distinguish failed protection restoration and unverified rollback flush from a clean skip.

Credits: psydel, F4SE Team, Nukem9. Both switches remain 0. Preserve `native/build/water-only-verified-backup`. Do not remove Necessity/CCCCC workarounds. Addictol compatibility still requires hook/behavior and isolated-game validation. CommonLib poison source remains separate and uncompiled.

Latest supplied AGENTS instructions require explicit per-file download approval (name/source/size); older blanket-download notes are superseded. No new downloads for this build.

Author: kcissicknasty. This is uncompiled development source, not an installable or validated release. No DLL exists. Metadata lists target versions; it does not prove ABI compatibility or successful game tests.

The first draft implements an opt-in, narrowly guarded data correction for the two vanilla player poison Perception effects. It clears their resistance reference only when the expected Perception/PoisonResistance/ValueModifier combination is present and the winning file is Fallout4.esm. Already-corrected forms and non-vanilla winning overrides are left alone. The setting defaults off. This follows the documented data-fix approach; it is not yet the proposed generic engine apply/remove correction and does not repair existing corrupted saves.

Credit dphile for the Perception prevention work and original local source supplied through Necessity. The independent UFO4P tracker documents the resistance-data approach; no UFO4P code or plugin was copied. Permission references and conditions are in research/SEARCH-LOG.md. Preserve third-party library notices/source obligations if those libraries are compiled into a release.

Source uses the exact interfaces found in the local libxse CommonLibF4 tree. Windows SDK, C++ standard-library/toolset dependencies and xmake are missing from checked locations. Existing LLVM alone is insufficient for this SDK. Do not invoke dependency fetching, download/install tools, or execute downloaded binaries without KC's required authorization. No build or install command has been run.

Before enabling the prototype: compile with the actual SDK; validate the library's runtime metadata and address-ID handling across OG/NG/AE; verify GetFile(-1)'s winning-file semantics; confirm both poison records against the base master; test Addictol/UFO4P/Necessity/custom poison overrides; test saves and multiple poison stacks. No trampoline, engine code patch, heap replacement or executable-hook module is implemented here.

PA water radiation, bash/unarmed coverage, X+ loose mods, attachment/translation problems and ESP-limit expansion remain tracked work. Do not describe them as implemented by this source draft.

## First engine patch source — water pickup

Approved psydel95150 port now lives in src/water_pickup.h, dispatched at F4SE PostLoad after other plugins load. The installed game executable was found separately and is1.11.240.0; installed-runtime-bytes.json records its SHA256 and exact24-byte site. The earlier F4SE-Vibe AE reference is221 and remains unsuitable for240 validation. Only the240 water site is admitted; OG/NG/221 skip this module until equivalent evidence exists. The module defaults off, recognizes the original DLL and already-patched bytes, rejects unknown instructions, validates image/executable memory, writes only the four-byte displacement, and reports protection/cache failures. No additional runtime requirement introduced by this module.

verify_water_patch.py passed six static evidence checks. This is not a compile or gameplay test. The previous statement that no executable patch source exists is superseded by this section. No DLL has been produced. Retain psydel, F4SE Team and Nukem9 credits.
