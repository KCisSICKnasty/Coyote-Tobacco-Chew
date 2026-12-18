# Batch 3 Evidence Card 01 - IPCT DNAM Decal Texture Set

Status: **DRAFT / READ-ONLY RESEARCH ONLY**  
Date: 2026-11-24  
Scope: Evidence card + synthetic test plan only. **No production code changes** were made to `native/minimal/plugin.cpp`, `native/minimal/records.h`, `coyotetobaccochew.ini`, or `native/build/ae240-development/coyotetobaccochew.dll`.

## 1. Target

| Field | Value |
|---|---|
| Candidate ID | `BATCH3-01-IPCT-000E92B1-DNAM` |
| Record FormID | `0x000E92B1` (Fallout4.esm) |
| EditorID | `NPCRobotAssaultronClawvsFleshImpact` |
| Form type | `IPCT` / `BGSImpactData` |
| Source plugin | `Fallout4.esm` (vanilla base game record) |
| Fix type | Scalar pointer/FormID swap (op 2 style, 8-byte pointer slot) |
| Default state | Proposed **default OFF** (not wired) |

### Source bugfix provenance (DP-verified / local evidence)

| Evidence | Result |
|---|---|
| Local donor mod artifact | `F:\Claude\Sources\Coyote record-fix sources\Assaultron Melee Impact Fix\Assaultron melee impact fix.esp` |
| Imported donor archive name | `F:\Claude\Sources\Imported Donor Mods\Assaultron Melee Impact Fix-97094-1-0-1759776573\Assaultron melee impact fix.esp` (Nexus 97094, v1.0, as encoded in filename) |
| Nexus page fetch | `https://www.nexusmods.com/fallout4/mods/97094` returned HTTP 403 to `webfetch` in this environment; page text not cited. |
| Vanilla record verification | Read from local `D:\Claude\previs81\game\Data\Fallout4.esm` (331,776,576 B, read-only). IPCT `000E92B1` found at file offset `0x136676CB`, record size 202. |
| Cross-mod presence | Same DNAM value present in `Necessity 97677 1.6.3` local donor copy (`F:\Claude\Sources\Imported Donor Mods\Necessity 97677 1.6.3 2026-09-14T17-13Z oDXmuBj40\fomod\100-Necessity\necessity.esp`) for the same FormID. |
| DP-verified | **Partially verifiable locally**: defect/provenance is supported by local vanilla-vs-fix record diff and by the named Nexus 97094 donor artifact/Necessity inclusion. I cannot independently confirm the Nexus page description in this environment due 403; do not treat this as a web-cited Nexus claim. |

### Vanilla defect description

`NPCRobotAssaultronClawvsFleshImpact` (IPCT `000E92B1`) uses `DNAM` decal texture set `ImpactDecalDirt01` (TXST `00021FE7`) in vanilla Fallout4.esm. The Assaultron claw-vs-flesh impact should use a blood/blade-hit decal texture set, not a dirt decal. The fix swaps DNAM to `DecalBloodBladeHit` (TXST `0001F827`).

Observed record diff (vanilla vs fix/Necessity):

| Subrecord | Vanilla (Fallout4.esm) | Fix (97094 / Necessity) |
|---|---|---|
| EDID | `NPCRobotAssaultronClawvsFleshImpact` | same |
| DATA | identical (24 bytes) | identical |
| DODT | identical (36 bytes) | identical |
| DNAM | `00021FE7` (`ImpactDecalDirt01`, TXST) | `0001F827` (`DecalBloodBladeHit`, TXST) |
| SNAM | `000E92AF` | same |

## 2. Exact Runtime Layout

### C++ runtime member path

- `RE::BGSImpactData` (IPCT, `ENUM_FORM_ID::kIPCT`, form type 67 / `0x43`)
- Member: `RE::BGSImpactData::decalTextureSet`
- Type: `RE::BGSTextureSet*`
- Subrecord mapping: `DNAM` (Decal Texture Set)

### Offset / width / bitmask

| Property | Value | Evidence |
|---|---|---|
| Form base | `BGSImpactData` inherits `TESForm` (0x00) + `TESModel` (0x20) | CommonLibF4 headers |
| `data` | `BGSImpactData::data` at `0x50`, `sizeof(IMPACT_DATA_DATA)==0x18` | CommonLibF4 alandtse `TESForms.h` BGSImpactData definition; Ryan_mit same |
| `decalTextureSet` | `BGSImpactData::decalTextureSet` at **`0x68`** | CommonLibF4 alandtse `CommonLibF4/include/RE/Bethesda/TESForms.h` lines around BGSImpactData (shows `BGSTextureSet* decalTextureSet; // 68`), `static_assert(sizeof(BGSImpactData) == 0xC0)`. Ryan_mit `CommonLibF4/include/RE/Bethesda/TESForms.h` shows same field/offset and `sizeof==0xC0`. |
| Byte width | **8 bytes** (pointer-sized, x64) | x64 pointer slot; Coyote op 2 uses 8-byte pointer compare/swap |
| Bitmask | **None** (full pointer value) | N/A |
| Heap allocation | **None** | Pointer swap only; no array/entry allocation |

### Cross-runtime offset verification (OG/NG/AE)

| Reference | Path | BGSImpactData size | `decalTextureSet` offset | Notes |
|---|---|---:|---:|---|
| CommonLibF4 alandtse (Reference) | `F:\Claude\Sources\Reference\CommonLibF4\CommonLibF4\include\RE\Bethesda\TESForms.h` | `0xC0` | `0x68` | NG/AE-oriented CommonLibF4 reference; checked locally. |
| CommonLibF4 Ryan_mit | `F:\Claude\Sources\CommonLibF4-Ryan_mit\CommonLibF4\include\RE\Bethesda\TESForms.h` | `0xC0` | `0x68` | OG-leaning local source copy; checked locally. |
| CommonLibF4 shad0wshayd3 Reference | `F:\Claude\Sources\Reference\CommonLibF4-shad0w` | not confirmed by same class body grep | not confirmed | `BGSImpactData`/`decalTextureSet` definition not found by quick grep; do not claim verification from this ref without manual inspection. |

**Verification caveat:** I confirmed identical layout in alandtse and Ryan_mit headers. I did **not** prove OG 1.10.163 / NG 1.10.984 / AE 1.11.240 runtime addresses or in-binary struct layout by disassembly in this pass. Before wiring, confirm no runtime-specific divergence and add a runtime-guarded, default-off record-fix entry only after the normal Coyote record-fix build/test flow.

## 3. Expected Vanilla / Patched Values and Conflict Guards

### Values

| Field | Expected vanilla | Patched value |
|---|---|---|
| `BGSImpactData::decalTextureSet` (DNAM) | TXST `00021FE7` `ImpactDecalDirt01` (Fallout4.esm) | TXST `0001F827` `DecalBloodBladeHit` (Fallout4.esm) |
| Coyote record-fix op | `op=2` (form pointer swap), `size=8`, `offset=0x68`, `expectPlugin=Fallout4.esm`, `expectLocal=0x00021FE7`, `valuePlugin=Fallout4.esm`, `valueLocal=0x0001F827` | Apply only when current pointer resolves to expected vanilla form |

### Conflict / guard behavior

| Case | Expected behavior |
|---|---|
| Vanilla value present | Apply swap to patched value; count as applied. |
| Already patched value present (e.g. Necessity or 97094 already active/effective) | `AlreadyChanged`/no-op. No double-apply. |
| Different third-party value present (UFO4P, Addictol patch, user mod, other overhaul) | `AlreadyChanged`/no-op; **do not overwrite**. |
| Expected/value form missing/unresolved | `Missing`; no write. |
| Invalid form pointer / bad base | Existing engine null/lookup guards prevent write; no crash expected in synthetic test. |
| Addictol | No known overlap. Addictol coexist-only/no merge rule remains; Coyote fix must remain independent and guard on expected vanilla value. |
| UFO4P | No local UFO4P override of IPCT `000E92B1` found by local Sources scan; if UFO4P ever changes it to a different value, guard must leave it alone. |
| Necessity | Local Necessity 97677 1.6.3 contains the same DNAM value; guard makes Coyote idempotent/safe alongside Necessity. |

## 4. Synthetic Memory Test Specification (`tests/test_records.py`)

Add a new case block in `D:\Claude\coyote tobacco chew\native\tests\test_records.py` following existing op 2 style. **Do not apply production wiring in this pass.**

### Proposed test setup

```py
# Batch 3 candidate: IPCT 000E92B1 NPCRobotAssaultronClawvsFleshImpact DNAM decalTextureSet
make_form(0x00021FE7)  # ImpactDecalDirt01 TXST (vanilla)
make_form(0x0001F827)  # DecalBloodBladeHit TXST (patched)
ipct = make_form(0x000E92B1)
struct.pack_into('<Q', ipct, 0x68, forms[0x00021FE7])
ipct_dnam = Op(op=2, size=8, offset=0x68, expect=0x00021FE7, expectPlugin=0, value=0x0001F827, valuePlugin=0)
```

### Assertions

| Case | Setup | Expected |
|---|---|---|
| Vanilla apply | `ipct[0x68] == forms[00021FE7]` | `run(ipct_dnam, ipct) == APPLIED` and slot becomes `forms[0001F827]` |
| Second pass already | after apply | `run(ipct_dnam, ipct) == ALREADY` and slot remains `forms[0001F827]` |
| Already changed by third party | set slot to unrelated `forms[other]` or keep non-vanilla | `ALREADY` and slot unchanged |
| Missing expected/value form | remove `loaded`/base for relevant plugin or omit form in lookup context | `MISSING` or `ALREADY` depending on engine path; prefer explicit missing-form case with unloaded plugin resolution |
| Invalid/null form base | call with null/invalid form pointer through existing test harness API if supported | no write/crash; result must be safe skip/invalid per harness contract |

### Test naming

- `batch3 ipct 000E92B1 dnam applies on vanilla`
- `batch3 ipct 000E92B1 dnam second pass already`
- `batch3 ipct 000E92B1 dnam leaves foreign value alone`

### Notes

- The existing `run` helper in `test_records.py` uses `CoyoteTestApply` over the current record-fix op table; adding this case to that file means also adding a generated plan/op entry in the normal record-fix build path. That is **not done in this read-only pass**.
- If Batch 3 uses the separate `records_batch3_ops.h` harness first, mirror the same three cases there before wiring into `record_fixes.h`/`records.h` generation.

## 5. Proposed Default-off INI Key

Under `[RecordFixes]`:

```ini
; Batch 3 candidate - IPCT 000E92B1 NPCRobotAssaultronClawvsFleshImpact DNAM decal texture set (Assaultron claw vs flesh dirt decal -> blood blade hit)
; Default OFF: not wired in release build; requires runtime-verified implementation.
FixIPCTAssaultronClawVsFleshDecal=0
```

Compatibility note: `Necessity` may already provide the same effective fix; keep default OFF and preserve expected-vanilla guard so enabling Coyote is idempotent.

## Recommendation

This is the lowest-risk Batch 3 candidate found in local evidence: one IPCT record, one 8-byte pointer field, no heap allocation, no array mutation, clear vanilla-vs-fix diff, and Necessity agreement. Remaining work before any production wiring: confirm NG/AE header parity in an explicitly NG/AE header set, verify FormID resolution behavior through the Coyote plugin-base path for Fallout4.esm, add generated op + tests in the normal record-fix pipeline, and keep default OFF until game-tested.