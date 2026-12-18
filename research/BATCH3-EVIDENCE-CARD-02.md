# Batch 3 Evidence Card 02 - PERK DATA Playable Flag

Status: **DRAFT / READ-ONLY RESEARCH ONLY**  
Date: 2026-11-24  
Scope: Evidence card + synthetic test plan only. **No production code changes** were made to `native/minimal/plugin.cpp`, `native/minimal/records.h`, `native/minimal/record_fixes.h`, `native/tools/gen_record_fixes.py`, `coyotetobaccochew.ini`, or `native/build/ae240-development/coyotetobaccochew.dll`.

## 1. Target

| Field | Value |
|---|---|
| Candidate ID | `BATCH3-02-PERK-000EECC0-DATA-PLAYABLE` |
| Record FormID | `0x000EECC0` (Fallout4.esm) |
| EditorID | `MS17WiredReflexesPerk` |
| Form type | `PERK` / `BGSPerk` |
| Source plugin | `Fallout4.esm` (vanilla base game record) |
| Fix type | Scalar 1-byte field write (PerkData.playable bool), no bitmask needed |
| Default state | Proposed **default OFF** (not wired) |

### Source bugfix provenance (DP-verified / local evidence)

| Evidence | Result |
|---|---|
| Local donor mod artifact | `F:\Claude\Sources\Imported Donor Mods\Wired Reflexes-11680-1-0\WiredReflexes.esp` (folder name encodes Nexus 11680, v1.0) |
| Nexus page fetch | Not fetched in this environment; no Nexus page text cited. |
| Vanilla record verification | Read from local `D:\Claude\previs81\game\Data\Fallout4.esm` (read-only). PERK `000EECC0` (`MS17WiredReflexesPerk`) found; top-level DATA is 5 bytes `00 00 01 00 00`. |
| Donor record diff | Donor changes top-level PERK DATA to `00 00 01 01 00` (playable byte set). Donor also changes FULL/DESC from lstring refs to inline strings; this card scopes only the DATA.playable scalar fix. |
| DP-verified | **Partially verifiable locally**: local vanilla-vs-donor diff clearly shows the playable byte change. Nexus 11680 page description not independently verified in this environment; treat provenance as local-artifact evidence, not web-cited Nexus claim. |

### Vanilla defect description

`MS17WiredReflexesPerk` (PERK `000EECC0`) has `PerkData.playable == false` in vanilla Fallout4.esm while the perk is otherwise a single-rank perk (`numRanks==1`, `hidden==false`). The donor mod sets `playable` to true. The candidate fix is narrowly scoped to the top-level PERK DATA playable byte; it does not modify perk entries, conditions, description text, or icon/swf fields.

Observed top-level PERK DATA diff (vanilla vs donor):

| Byte | Meaning | Vanilla | Donor |
|---:|---|---:|---:|
| 0 | `trait` | `0x00` | `0x00` |
| 1 | `level` | `0x00` | `0x00` |
| 2 | `numRanks` | `0x01` | `0x01` |
| 3 | `playable` | `0x00` | `0x01` |
| 4 | `hidden` | `0x00` | `0x00` |

## 2. Exact Runtime Layout

### C++ runtime member path

- `RE::BGSPerk` (PERK, `ENUM_FORM_ID::kPERK`, form type 38 / `0x26`)
- Member: `RE::BGSPerk::data` (`RE::PerkData`) at `0x58`
- Field: `RE::PerkData::playable` (bool / std::int8_t in layout, 1 byte) at `PerkData+0x03`
- Runtime address: `BGSPerk + 0x58 + 0x03 = 0x5B`

### Offset / width / bitmask

| Property | Value | Evidence |
|---|---|---|
| `BGSPerk::data` | `0x58` | CommonLibF4 headers below |
| `PerkData::playable` | `+0x03` within `PerkData` | `PerkData` layout in all 3 refs |
| Runtime byte offset | **`0x5B`** | `0x58 + 0x03` |
| Byte width | **1 byte** | `bool`/1-byte field |
| Bitmask | **None** (full byte compare/write; could also be masked, but not needed) | Single-byte boolean field |
| Heap allocation | **None** | In-place scalar write; no entries/conditions/arrays |

### Cross-runtime offset verification (OG/NG/AE CommonLibF4 headers)

| Reference | Path | `BGSPerk` size | `data` offset | `PerkData` size | `playable` offset | Notes |
|---|---|---:|---:|---:|---:|---|
| CommonLibF4 alandtse | `F:\Claude\Sources\Reference\CommonLibF4\CommonLibF4\include\RE\Bethesda\TESForms.h` | `0x98` | `0x58` | `0x5` | `0x3` | Checked locally; `PerkData` and `BGSPerk` static_asserts present. |
| CommonLibF4 shad0wshayd3 | `F:\Claude\Sources\Reference\CommonLibF4-shad0w\include\RE\B\BGSPerk.h`, `.../include/RE/P/PerkData.h` | `0x98` | `0x58` | `0x5` | `0x3` | Checked locally; separate PerkData header. |
| CommonLibF4 Ryan_mit | `F:\Claude\Sources\CommonLibF4-Ryan_mit\CommonLibF4\include\RE\Bethesda\TESForms.h` | `0x98` | `0x58` | `0x5` | `0x3` | Checked locally; inline PerkData/BGSPerk definitions. |

**Verification caveat:** Header layout is identical across the three refs. I did not perform binary/runtime disassembly for OG 1.10.163 / NG 1.10.984 / AE 1.11.240 in this pass. Before wiring, confirm the runtime offset in the target binaries/address library context as needed and keep the fix default-off until tested.

## 3. Expected Vanilla / Patched Values and Conflict Guards

### Values

| Field | Expected vanilla | Patched value |
|---|---|---|
| `BGSPerk::data.playable` (PERK DATA byte 3) | `0x00` | `0x01` |
| Proposed engine op | `op=1` scalar, `size=1`, `offset=0x5B`, `expect=0x00`, `value=0x01` | Apply only when current byte is exactly vanilla expected value |

### Conflict / guard behavior

| Case | Expected behavior |
|---|---|
| Vanilla value present | Write `0x01`; count as applied. |
| Already patched by donor/another mod | `AlreadyChanged`/no-op. |
| Different third-party value | `AlreadyChanged`/no-op; do not overwrite. |
| Missing/unresolved form | `Missing`; no write. |
| Addictol | No known overlap with PERK playable flag on `MS17WiredReflexesPerk`. Addictol coexist-only/no merge. |
| UFO4P | No local evidence of UFO4P changing this specific byte in scanned sources; if changed, expected-value guard preserves it. |
| Necessity | No local evidence of Necessity overriding PERK 000EECC0 in the scanned copy; guard remains idempotent. |

## 4. Synthetic Memory Test Specification (`tests/test_records.py`)

Add cases following existing scalar op style. **Do not apply production wiring in this read-only pass.**

### Proposed test setup

```py
wr = make_form(0x000EECC0)
struct.pack_into('<B', wr, 0x5B, 0x00)
wr_playable = Op(op=1, size=1, offset=0x5B, expect=0x00, value=0x01, expectPlugin=0xFF, valuePlugin=0xFF)
```

### Assertions

| Case | Setup | Expected |
|---|---|---|
| Vanilla apply | `wr[0x5B] == 0x00` | `run(wr_playable, wr) == APPLIED` and byte becomes `0x01` |
| Second pass idempotency | after apply | `run(wr_playable, wr) == ALREADY` and byte remains `0x01` |
| Foreign value preservation | set byte to `0x02` or another non-vanilla value | `run(wr_playable, wr) == ALREADY` and byte unchanged |

### Test naming

- `batch3 perk 000EECC0 playable applies on vanilla`
- `batch3 perk 000EECC0 playable second pass already`
- `batch3 perk 000EECC0 playable leaves foreign value alone`

### Implementation note

`gen_record_fixes.py` currently has no `PERK` handler. Wiring this candidate will require adding a minimal PERK scalar/flag path (or a narrowly scoped special case) with layout assertion coverage. Keep it default-off and add only the proven byte write.

## 5. Proposed Default-off INI Key

Under `[RecordFixes]`:

```ini
FixPERKWiredReflexesPlayable=0
```

## Recommendation

This is a clean, low-risk scalar candidate: 1 byte, offset 0x5B, no heap allocation, no condition/entry/array mutation, and identical layout across alandtse, shad0wshayd3, and Ryan_mit. Main integration cost is adding a minimal PERK handler in `gen_record_fixes.py`/layout assertions; runtime behavior should remain default-off until tested. The donor ESP also contains inline FULL/DESC text changes, but this card intentionally scopes the fix to the gameplay-relevant `PerkData.playable` byte only.