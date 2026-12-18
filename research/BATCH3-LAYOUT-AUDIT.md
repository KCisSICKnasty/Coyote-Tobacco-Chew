# Batch 3 Layout Audit (NPC_/WEAP/IPCT/PERK/MGEF/ENCH)

Date: 2026-11-24  
Scope: Read-only layout/feasibility audit for Batch 3 record families. No Coyote release DLL, `native/minimal/plugin.cpp`, `native/minimal/records.h`, or `coyotetobaccochew.ini` was modified by this audit.

## Guardrails

- Release DLL unchanged: `native/build/ae240-development/coyotetobaccochew.dll` (28,160 B, SHA256 `e2d45a35362cbb06f15bf55a256514dc5441d38b87773279146d39ba9bb6bd36`, per existing build manifest/HANDOFF).
- No GPL/third-party code copied into `native/minimal/`.
- Reference repos are reference-only.
- No Nexus downloads/integration performed.

## Reference Repos (approved 10 only)

| Key | URL | Commit SHA | Local Path |
|---|---|---|---|
| commonlibf4 | https://github.com/alandtse/CommonLibF4 | `15f504eacd90df1e586767c02f21a5f329c3f821` | `F:\Claude\Sources\Reference\CommonLibF4` |
| commonlibf4-ng | https://github.com/shad0wshayd3-FO4/CommonLibF4 | `5bf0ee911e9a4218638617271940cc4103a52e97` | `F:\Claude\Sources\Reference\CommonLibF4-shad0w` |
| addictol | https://github.com/Dear-Modding-FO4/Addictol | `8f0613c4d5beb6cca0051872681caf6262931e04` | `F:\Claude\Sources\Reference\Addictol` |
| f4se-dev | https://github.com/ianpatt/f4se | `6f6a7caa9aeaebc957a70d934b6ab6b80eb768b2` | `F:\Claude\Sources\Reference\F4SE-dev` |
| gc-bug-fix | https://github.com/Nukem9/fallout4-gc-bug-fix | `f52e9a7593838c8031f7e46e489ced3b28ca4dc1` | `F:\Claude\Sources\Reference\fallout4-gc-bug-fix` |
| openfallout4 | https://github.com/ZehMatt/OpenFallout4 | `ad28539760403c31ade1d15eb2aa8cb4eec41a87` | `F:\Claude\Sources\Reference\OpenFallout4` |
| clibutil | https://github.com/powerof3/CLibUtil | `5f845f38089c7ee92f01c000de420570b8cfee0c` | `F:\Claude\Sources\Reference\CLibUtil` |
| xedit-defs | https://github.com/TES5Edit/TES5Edit | `99a0f9dc024cc872b86e08403c75db8c68bb1854` | `F:\Claude\Sources\Reference\TES5Edit` |
| champollion | https://github.com/Orvid/Champollion | `bc961a0bdfb4831f8240e6dacee0818b4bf81e00` | `F:\Claude\Sources\Reference\Champollion` |
| nifxml | https://github.com/niftools/nifxml | `970a6238218a106daaeb89a61bcda0eeaf9d08c4` | `F:\Claude\Sources\Reference\nifxml` |

## Inputs

- xEdit definitions source: `F:\Claude\Sources\Reference\TES5Edit\Core\wbDefinitionsFO4.pas` (parsed by `native/tools/verify_xedit_defs.py`).
- Generated layout manifest: `D:\Claude\coyote tobacco chew\build\xedit-subrecord-layouts.json` (59,238 bytes, SHA256 `60530568f4136396048303acb794df5083108022c58d56760d3df5653213169e`, 14 record definitions parsed).
- Batch 3 op test harness: `native/prototypes/test_batch3_ops_harness.cpp`, `tests/test_batch3_ops.py`.
- Batch 3 op header: `native/minimal/records_batch3_ops.h`.

## Test Execution

- Command: `py -3 "D:\Claude\coyote tobacco chew\tests\test_batch3_ops.py"`
- Result: **PASS** — `Batch 3 synthetic memory cases passed: 11`
- Build note: test harness compiled with clang-cl; `_fltused` symbol added to `test_batch3_ops_harness.cpp` to satisfy `/NODEFAULTLIB` float linkage. LLVM path detection updated in `tests/test_batch3_ops.py` to include the installed BethesdaGhidraScripts LLVM bin.

## Manifest Status / Caveats

- The previously generated `build/xedit-subrecord-layouts.json` was found to contain 59,238 null bytes; it was regenerated with `verify_xedit_defs.py`.
- The current parser is coarse: it captures record/subrecord presence and some scalar sizes, but many subrecords resolve as `kind=unknown` or `size=None`, and form-link/array/struct fields are often unresolved. This manifest is **evidence of parsed xEdit definition shape**, not a complete runtime field-offset oracle.
- Before any Batch 3 runtime write implementation, specific field offsets/sizes must be proven against the target runtime layout (CommonLibF4/RE class layout for the exact runtime, and/or verified binary/RDB evidence) and covered by synthetic mutation tests.

## Per-Record Audit

### NPC_ (TESNPC / "Non-Player Character")

- **xEdit manifest:** 71 subrecords parsed. Named/typed examples: `ACBS` struct size unresolved; `DNAM` struct; `MWGT` struct size 12; `MRSV` struct size 20; `NAM6/NAM7/NAM4/FMIN` float size 4; `NAM8` integer size unresolved. Many form links/arrays are unresolved kinds (`wbFormIDCk`, `wbRArrayS`, `wbRStruct`).
- **CommonLibF4 refs:** `TESNPC` forward-declared in `CommonLibF4/include/RE/Bethesda/TESForms.h:79`; related actor/NPC usage appears throughout `RE/Bethesda/Actor.h`.
- **Risk:** High. NPC_ has complex nested structs, arrays, face/tint data, and form-link collections. Blind scalar writes are unsafe.
- **Audit verdict:** **Defer runtime writes.** Only consider narrowly-scoped, proven scalar/flag fields with explicit runtime offset verification and existing-value guards.

### WEAP (TESObjectWEAP / "Weapon")

- **xEdit manifest:** 34 subrecords parsed. `DNAM/FNAM/CRDT` structs present but sizes unresolved; `MASE` integer unresolved; many form links unresolved; damage/enchantment/model subrecords unresolved.
- **CommonLibF4 refs:** `TESObjectWEAP` class in `CommonLibF4/include/RE/Bethesda/TESBoundObjects.h:526` (forward decl in `TESForms.h:77`).
- **Risk:** High. WEAP has nested data structs and version/runtime-shape sensitivity (especially DNAM/CRDT/instance data). Current Coyote already has `LaserMusketNeverEnding` as a targeted AE240-only patch with strict signature checks; that does not generalize to arbitrary WEAP field writes.
- **Audit verdict:** **Defer broad WEAP record-fix writes.** Any candidate must be isolated, runtime-version-gated, signature/offset-verified, and tested as a dedicated module/op.

### IPCT (BGSImpactDataSet / "Impact")

- **xEdit manifest:** 11 subrecords parsed. `DATA` struct unresolved; multiple form links (`DNAM/ENAM/SNAM/NAM1/NAM3/NAM2`) unresolved kinds; `FNAM` float size 4.
- **CommonLibF4 refs:** `BGSImpactDataSet` forward-declared in `CommonLibF4/include/RE/Bethesda/FormComponents.h:81` and `RE/Bethesda/TESForms.h:143`.
- **Risk:** Medium-high. Small record, but current manifest does not resolve struct layout. `FNAM` float is a possible narrow candidate only after runtime offset verification.
- **Audit verdict:** **Candidate for narrow scalar audit only** (`FNAM`/verified DATA fields). No implementation without proven offset/expected-value guard.

### PERK (BGSPerk / "Perk")

- **xEdit manifest:** 11 subrecords parsed. `DATA` struct unresolved; `Effects` `wbRArrayS` unresolved; form links and strings unresolved.
- **CommonLibF4 refs:** `BGSPerk` in `CommonLibF4/include/RE/Bethesda/FormComponents.h:89` and `RE/Bethesda/TESForms.h:134`; related `BGSPerkEntry`/`BGSPerkRankArray` nearby.
- **Risk:** High. Perk entries/effects are complex and behavior-sensitive; bad writes can affect progression/combat broadly.
- **Audit verdict:** **Defer.** Not suitable for generic guarded scalar patching without deep effect-graph understanding.

### MGEF (EffectSetting / "Magic Effect")

- **xEdit manifest:** 10 subrecords parsed. `DATA` struct unresolved; `Counter Effects` array unresolved; `DNAM` lstring unresolved.
- **CommonLibF4 refs:** `EffectSetting` declared in `CommonLibF4/include/RE/Bethesda/TESForms.h:55` (also referenced by other headers).
- **Risk:** Very high. Magic effects drive gameplay state, conditions, archetypes, and actor values; layout/semantics are easy to break.
- **Audit verdict:** **Defer.** Requires targeted, version-verified field map and strong behavioral/game test plan before any write path.

### ENCH (EnchantmentItem / "Enchantment")

- **xEdit manifest:** 5 subrecords parsed. `ENIT` struct unresolved; other entries unresolved.
- **CommonLibF4 refs:** `EnchantmentItem` in `CommonLibF4/include/RE/Bethesda/FormComponents.h:95` and `RE/Bethesda/TESForms.h:58`.
- **Risk:** High. ENIT contains cost/charge/cast-type semantics; effect lists are linked structures.
- **Audit verdict:** **Defer broad writes.** Only narrow ENIT scalar fields could be candidates after exact runtime layout proof.

## Batch 3 Op Harness Assessment

- `records_batch3_ops.h` provides generic guarded read/write primitives: scalar, masked flag, nested scalar, nested masked flag, float-with-epsilon, and `VirtualQuery` readability checks.
- The harness validates pointer/null/unmapped/noaccess/expected-value guard behavior in synthetic memory. It **does not** prove any real FO4 record field offset or runtime object layout.
- This is suitable as a safety primitive baseline, but not sufficient to enable Batch 3 record writes.

## Recommendation / Next Step

1. **Do not wire Batch 3 record-fix ops into `plugin.cpp`/`records.h` yet.**
2. For any specific candidate fix, create a per-field evidence card: record, field/subrecord, runtime version(s), proven offset/size, expected vanilla value, patched value, source evidence (xEdit + CommonLibF4 + binary/RDB as needed), and synthetic mutation test.
3. Start with smallest/lowest-risk candidates only (likely isolated scalar fields in IPCT/ENCH/WEAP after proof), not NPC_/PERK/MGEF complex graphs.
4. Keep all new Batch 3 work default-off until runtime-verified and game-tested.

## Files Created/Updated in This Pass

- Created: `research/BATCH3-LAYOUT-AUDIT.md`
- Regenerated: `build/xedit-subrecord-layouts.json` (prior file was null bytes)
- Updated: `tests/test_batch3_ops.py` (LLVM path detection)
- Updated: `native/prototypes/test_batch3_ops_harness.cpp` (`_fltused` for /NODEFAULTLIB float linkage)
- Not modified: `native/build/ae240-development/coyotetobaccochew.dll`, `native/minimal/plugin.cpp`, `native/minimal/records.h`, `coyotetobaccochew.ini`
