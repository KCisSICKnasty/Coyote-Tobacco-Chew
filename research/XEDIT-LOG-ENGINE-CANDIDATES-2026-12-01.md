# KC xEdit error-check logs -> engine-level fix candidates (2026-12-01)

KC asked (2026-12-01): "Utilize my xEdit error check logs for extra fixes for Coyote Tobacco Chew to fix on the engine level."

## Inputs

- Full load-order Check for Errors, 2026-11-16 21:24 (newest): `Working Notes/Suite Expansion/xedit-log-2026-11-17/FO4Edit_log-2026-11-16-2124.txt`, parsed earlier into `errors.json` (364 plugins).
- Older full run, 2026-11-02: `F:\Claude\backup\Documents and Miscellaneous\FO4Edit_log 2026-11-02.txt`. Superseded by 11-16 for base records (same masters); not re-parsed.
- Loader log `D:\xEdit 4.1.5q\FO4Edit_log.txt`: covered by AUDIT-BASE-CC-RECORD-ERRORS-2026-11-24.md.
- Vanilla bytes read from the copy at `D:\Claude\previs81\game\Data\Fallout4.esm` (the live game folder was not touched).
- Overlap: UFO4P 2.2.2a, Community Fixes Merged, Necessity (NG/AE standard) record headers searched.

Only base game, DLC and CC records are Coyote's business. Errors inside other mods belong to those mods (KC's own mods were fixed in the 11-17 pass).

## Result: 5,065 errors in 112 base/DLC/CC plugins, 296 groups

Tools: `research/tools/xedit_base_errors.py` (grouping) -> `xedit-base-errors-2026-11-16.json`; `research/tools/xedit_engine_buckets.py` -> `xedit-base-error-buckets-2026-11-16.json`.

| Bucket | Errors | Engine-level verdict |
|---|---:|---|
| Previs/combined-ref index (CELL XCRI/XPRI) | 2,488 | No. Precombine index data; the engine skips dead entries. Fixing needs previs regeneration, not a DLL. |
| Face morph index (FaceGen) | 997 | No. Editor-side morph index warnings; faces come from baked FaceGen. |
| Reference groups (XRFG/RFGP) | 372 | No. Previs/ref-group bookkeeping. |
| Script VMAD properties/aliases | 341 | No. Papyrus gets None; fixing means changing script intent. Not DLL scope. |
| Navmesh precut / door links | 301 | No. Navmesh data. |
| Conditions on missing quest stage/alias | 171 | No. Evaluates false as shipped; a native "fix" would invent quest logic. |
| Conditions with NULL/unresolved params | 142 | Not now. Needs a condition-patching op and per-record intent proof (AbPerk* HasPerk NULL, Story Manager NULL keyword). 11-24 audit reached the same call. |
| Unknown enum bytes (AIDT, XBSD) | 70 | No. Junk/unused bytes the engine ignores. |
| Scene/package refs, quest alias links | 93 | No. Quest/scene authoring. |
| SCOL NULL part | 22 | No. Engine skips null parts. |
| NULL actor sounds (Nukatron), LCTN removed refs, partial-form notes | 22 | No. Harmless at runtime. |
| Other | 39 | Reviewed below. |

## Actionable candidate

### EquipSlotConditionActorValue: Fallout4.esm EQUP:0001A02F MiddleHand

- Vanilla bytes: `DATA 04000000`, `ANAM 0E000000`. Form `0x0000000E` is a hardcoded CONT. RightHand (`EQUP:00013F42`) and LeftHand (`EQUP:00013F43`) use AVIF `0xB3` and `0xB2`. xEdit: "Found a CONT reference, expected: AVIF,FFFF,NULL".
- Runtime: `BGSEquipSlot::conditionActorValue` (`ActorValueInfo*`) at `+0x40`, size `0x48` (CommonLibF4-shad0w NG/AE `RE/B/BGSEquipSlot.h`). If the loader stores the raw form pointer, the engine treats a TESObjectCONT as an ActorValueInfo. NULL is a valid value.
- Fix: guarded op 2 (form pointer): if the slot equals the Fallout4.esm form `0x0E`, set it to NULL. If it is already NULL (loader typed-cast it), or anything else, log it as already changed.
- Overlap: not overridden by UFO4P 2.2.2a, CFM or Necessity. No Addictol module covers EQUP data.
- Gameplay impact: likely small. Nothing vanilla seems to equip into MiddleHand, so the bad pointer may never be read. Worth having as a low-risk safety fix, not a headline feature.
- Status: not wired. `gen_record_fixes.py` builds ops from donor-plugin diffs, so a hand-authored op needs a small generator extension plus an EQUP layout assert (`EQUP: 0x48`). Default would be 0 until a tester confirms the log line.

### Rejected after reading the vanilla bytes

- ALCH:00000827 HC_SleepEffect_Rested and ALCH:0000087B HC_ThirstEffect_Hydrated: xEdit shows a NULL MGEF, but the master records carry no EFID/EFIT at all (survival status markers with empty effect lists). Nothing to fix at runtime.
- SPEL:02007528 DLC03VRDataRetrieverAbility (DLCCoast) NULL MGEF: needs a DLCCoast byte read before deciding. An effect item with a NULL base effect is the one shape here that could matter (the engine would skip or mis-handle it). Next step: dump it from DLCCoast.esm and check whether any code path dereferences it.
- NAVI NULL NAVM entries, REGN WNAM, REFR XMSP, SCCO SNAM: editor/world data, not engine defects.

## Bottom line

KC's logs mostly hold editor-side data errors the engine already tolerates. One real type-confusion defect (MiddleHand) is a clean engine-level fix and has an evidence card above. One more (DLCCoast SPEL) needs a byte read. Nothing here was rushed into the 1.0.0 tester build.
