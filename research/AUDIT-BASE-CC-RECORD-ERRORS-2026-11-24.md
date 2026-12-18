# Audit: Base Game + Creation Club Record Errors (Read-Only)

Date: 2026-11-24  
Scope: Read-only research/evidence-card drafting for potential Coyote Tobacco Chew native runtime `RecordFixes` candidates in `Fallout4.esm`, `DLC*.esm`, and installed `cc*.esl`/`cc*.esm`.  
No production code, generated record-fix tables, INIs, or release DLL were modified.

## Guardrails / Verification

- Release DLL verified unchanged at audit start and end: `D:\Claude\coyote tobacco chew\native\build\ae240-development\coyotetobaccochew.dll`, **28,160 bytes**, SHA256 **`E2D45A35362CBB06F15BF55A256514DC5441D38B87773279146D39BA9BB6BD36`**.
- No downloads performed.
- No files in `D:\SICKnasty Suite` modified (read-only observation only where applicable).
- Coyote rule preserved: runtime `RecordFixes` candidates must use expected-vanilla value guards; no-op when already patched by 92476/UFO4P/CFM/Addictol/other mod; no-op when target CC plugin is not installed.

## 1) Nexus 92476 Overlap Baseline (Local Inventory)

### Found locally

| Field | Value |
|---|---|
| Nexus mod | `92476` — Fallout 4 DLC Consistency Patch (per .meta) |
| Local file | `F:\Claude\Sources\Imported Donor Mods\downloads\DLCCoast Deltas-Fallout4-92476-1-11-221-0-401338.7z` |
| Size | 1,033,873,103 bytes |
| .meta | `F:\Claude\Sources\Imported Donor Mods\downloads\DLCCoast Deltas-Fallout4-92476-1-11-221-0-401338.7z.meta` (modID=92476, fileID=401338, name=`DLCCoast Deltas`, modName=`Fallout 4 DLC Consistency Patch`, version=`1.11.221.0`) |
| Archive contents (7z list) | `Data/DLCCoast - Geometry.csg.vcdiff`, `Data/DLCCoast - Main.ba2.vcdiff`, `Data/DLCCoast - Textures.ba2.vcdiff`, `Data/DLCCoast.cdx.vcdiff`, `Data/DLCCoast.esm.vcdiff` |

### Overlap assessment

- This local artifact is a **delta/vcdiff patch set for DLCCoast**, not an inspectable `.esp/.esl/.dll` plugin override. I did not apply or extract it.
- I cannot enumerate FormID/record overrides from the vcdiff files in this read-only pass.
- No other obvious local `92476`/`DLC Consistency Patch` plugin folder was found by name in `F:\Claude\Sources` or `D:\SICKnasty Suite\mods` during this scan.

**Status:** `92476 found locally as delta archive; FormID override list NOT enumerated (vcdiff). Enforce Expected-Vanilla Guard on All Candidates; request plugin/file/FormID list from user if Coyote needs to avoid specific 92476 overrides.**

## 2) FO4Edit Background Loader Log Triage

Source: `D:\xEdit 4.1.5q\FO4Edit_log.txt` (read-only grep).

### Benign loader artifacts (do not patch in coyotetobaccochew.dll)

| Observed message | Example log lines | Classification | Why not a Coyote runtime fix |
|---|---:|---|---|
| `Warning: File contains duplicated top level group: GRUP Top "..."` | 238,240,242,244,246,248,250,252,254,256,258,260,264 (Fallout4.esm, 00:27) and repeated at 802-828 (00:28) | Benign ESM loader artifact | Top-level GRUP duplication/ordering is a plugin file-structure condition handled by xEdit/loader parsing; Coyote RecordFixes operates on runtime form fields, not ESM GRUP structure. Patching at runtime would not repair file structure and risks masking unrelated issues. |
| `Warning: File contains empty top level group: GRUP Top "TREE"` / `GRUP Top "CLFM"` | 262 (Fallout4.esm TREE), 515 (DLCNukaWorld.esm CLFM) | Benign ESM loader artifact | Empty top-level groups are harmless file-format artifacts; no runtime form-field defect to guard/fix. |
| `<Note: ... was injected into Fallout4.esm / DLCCoast.esm>` | 342: `[NAVM:00218D3F] ... was injected into Fallout4.esm` | Benign/informational loader note | xEdit injection notes indicate load-time record placement behavior, not a corrupt scalar/flag/FormID field in a base/CC record that Coyote should mutate. |

These are **not** candidates for `native/minimal/record_fixes.h` / runtime RecordFixes.

### Real packaging/archive issue (not a DLL fix)

| Observed issue | Classification | Evidence / note | Action |
|---|---|---|---|
| `[armada - Main.ba2] Invalid chunks count 0` | Packaging/archive issue (BA2) | Reported in task context as an observed FO4Edit loader error. I did not find the exact string in the current `D:\xEdit 4.1.5q\FO4Edit_log.txt` by grep during this pass; document as reported observation, not as a current-log verified line. | Treat as `armada - Main.ba2` packaging/archive defect to investigate/fix in ARMADA packaging. **Not** a Coyote runtime RecordFix. |

## 3) Base Game / CC Candidate Scan (Conservative)

### Inputs reviewed (read-only)

- `D:\Claude\coyote tobacco chew\native\build\record-fixes-plan.json` (existing Coyote coverage: 68 ops, 15 groups).
- `D:\Claude\coyote tobacco chew\native\minimal\records.h` (supported op kinds: scalar, formptr, masked flags, LVLI replace/remove, OTFT array replace, CONT replace/append, etc.; no heap-realloc unsafe patterns beyond existing guarded alloc path).
- Local vanilla data: `D:\Claude\previs81\game\Data\Fallout4.esm` present (read-only). DLC/CC presence not exhaustively inventoried in this pass.
- Local overlap sources present: UFO4P (`F:\Claude\Sources\Armor & Outfits\Unofficial Fallout 4 Patch 4598 2.2.2a ...`), CFM-related sources not fully enumerated in this pass, Addictol coexist-only rule active.

### Current Coyote coverage (do not duplicate)

Existing groups in `record-fixes-plan.json`: `CaravanGuardUnderArmor`, `TrapperUnderArmor`, `BunkerHillVendors`, `GasMaskHat`, `SettlerUnderArmor`, `NoBoSLootFromForged`, `TechnicalDocumentsEarly`, `UnRandomizedWorkshopTurrets`, `BuoyancyFixes`, `CreatureUnarmedReach`, `NPCsUseJunkJet`, `FixIPCTAssaultronClawVsFleshDecal` (default 0), `LeveledRelaySynths`, `BradleeKeepsOwnName`, `WeavesWithoutRailroad` (default 0).

### Prioritized shortlist (safe scalar/flag/FormID-pointer only)

| Priority | Candidate | Plugin/FormID | Proposed op | Expected vanilla -> patched | Overlap / guard | Status |
|---:|---|---|---|---|---|---|
| P1 | Batch 3-02 PERK playable byte | `Fallout4.esm` `PERK:000EECC0` `MS17WiredReflexesPerk`, `BGSPerk.data.playable` @ `0x5B`, size 1 | scalar | `0x00 -> 0x01` | Local donor Nexus 11680 exists; no known Addictol overlap; expected-vanilla guard; needs PERK handler in gen_record_fixes.py. | **Evidence card drafted** (`research/BATCH3-EVIDENCE-CARD-02.md`), not wired. |
| P2 | Base/DLC WEAP DNAM flags/scalars | `Fallout4.esm`/`DLC*.esm` only after donor+vanilla diff | scalar/flags (op1/op7) | per-candidate | Must exclude UFO4P/CFM/Addictol/92476; only proven DNAM fields. | **Needs targeted donor+vanilla diff pass**. |
| P3 | Base/DLC NPC_ ACBS flags | `Fallout4.esm`/`DLC*.esm` only after donor+vanilla diff | flags (op7) | per-candidate | Must exclude UFO4P/CFM/Addictol/92476; avoid behavior/polity changes. | **Needs targeted donor+vanilla diff pass**. |
| P4 | CC records | `cc*.esl`/`cc*.esm` | scalar/flags/formptr only | per-candidate | **Hard requirement:** no-op if CC plugin not installed; expected-vanilla guard; 92476 overlap unknown for CC deltas beyond DLCCoast vcdiff. | **Not enumerated this pass; requires CC inventory + 92476 list.** |

### Exclusions

- No GRUP/ESM structure fixes.
- No BA2 packaging fixes in runtime DLL.
- No heap reallocations/array insertions beyond already-supported guarded engine ops, and no new unsafe ops.
- No GPL code, no 92476 binary/bytes copied, no `.esp` shipped.

## 4) Recommended next step

1. Obtain/confirm full Nexus 92476 plugin/FormID override list (or installed plugin) to make overlap deterministic; current local artifact is DLCCoast delta vcdiff only.
2. Run a targeted read-only donor-diff pass for Fallout4.esm/DLC*.esm WEAP DNAM and NPC_ ACBS scalar/flag fixes that are present in local trusted donor sources, then verify against UFO4P/CFM/Addictol and Coyote existing plan.
3. For CC, inventory installed `cc*.esl/.esm` in `D:\Claude\previs81\game\Data` and only propose candidates with explicit plugin-present guards and expected-vanilla checks.

## End-state verification

- `native/build/ae240-development/coyotetobaccochew.dll` remains **28,160 bytes**, SHA256 **`E2D45A35362CBB06F15BF55A256514DC5441D38B87773279146D39BA9BB6BD36`**.
## 5) Part B - Targeted Python Heuristic Scan (2026-11-24, post-fix)

- **Script (ephemeral):** `D:\Claude\coyote tobacco chew\build\_scan_base_cc.py` (read-only; deleted after run). Report: `D:\Claude\coyote tobacco chew\build\_scan_base_cc_report.json`.
- **Data scanned:** `D:\SteamLibrary\steamapps\common\Fallout 4\Data` — 180 plugins (7 base/DLC + 173 `cc*.esl/.esm`), 2,244,672 own records indexed.
- **Overlap sources:** UFO4P = `F:\Claude\Sources\Armor & Outfits\Unofficial Fallout 4 Patch 4598 2.2.2a 2026-08-18T21-17Z seiQXqqfJ\Unofficial Fallout 4 Patch.esp`; CFM = `F:\Claude\Sources\SICKnasty Merge\mods\Community Fixes Merged\Community Fixes Merged.esp`.
- **Checks performed (targeted heuristic):** LVLI LVLO null/unresolved FormID; COBJ CNAM/FVPA null/unresolved; NPC_ DOFT/INAM/ZNAM null/unresolved; ARMO/WEAP obvious non-playable flags (heuristic); Coyote existing plan IDs excluded. OMOD DATA property refs and CTDA deep function/param-type validation were not fully parsed (conservative skip to avoid noise).
- **Scanner bug found/fixed:** initial run had a formid-key collision false positive (CC ESLs with only Fallout4.esm master share own-index space with DLCCoast in raw formid keys), producing invalid 215/201 "unresolved" results. Fixed by keying index as `(plugin_lower, local)` and O(1) master-local resolution. Corrected rerun below.

### Corrected findings

| Total | UFO4P-handled | CFM-handled | Both | Unhandled |
|---:|---:|---:|---:|---:|
| 1 | 1 | 0 | 0 | 0 |

| Finding | Source | Record | Kind | Severity | Overlap | Detail |
|---|---|---|---|---|---|---|
| 1 | `DLCCoast.esm` | `LVLI 0105430C` | `LVLI_UNRESOLVED_LVLO` | medium | UFO4P | LVLO references unresolved `01048856` (handled by UFO4P override; not a Coyote candidate) |

### Top unfixed Base/CC candidates (this pass)

- **None found by this targeted heuristic pass.** No unhandled null/unresolved LVLI/COBJ/NPC_ refs or obvious ARMO/WEAP non-playable flags were detected in scanned base/DLC/CC records after UFO4P/CFM/Coyote-plan exclusion.
- **Not proof of absence:** this was a narrow heuristic scan. It did not exhaustively validate CTDA function parameter types, OMOD DATA property form refs, quest/script/objective integrity, broken condition stacks, or all gameplay-affecting semantic bugs. 92476 FormID overlap remains unenumerated (vcdiff-only local artifact).

### Recommended next targeted pass

1. Parse CTDA with a FO4 function-param table (GetItemCount/HasPerk/GetStage/GetQuestRunning/GetInCell/GetIsID etc.) and flag null/wrong-type form params, cross-checked against UFO4P/CFM.
2. Parse OMOD DATA property entries for null/unresolved form refs with proper property-type awareness.
3. Run donor-diff validation for specific known bugfix mods (WEAP DNAM/NPC_ ACBS/PERK DATA) against vanilla+UFO4P+CFM+Addictol+92476, producing evidence cards only for proven scalar/flag cases.

## 6) Part B follow-up - CTDA/OMOD targeted pass (2026-11-24, read-only heuristic)

- **Script:** `D:\Claude\coyote tobacco chew\build\_ctda_scan.py` (ephemeral, read-only). Report: `D:\Claude\coyote tobacco chew\build\_ctda_scan.json`.
- **Scope:** Fallout4.esm + DLC*.esm + 173 cc*.esl/.esm in `D:\SteamLibrary\steamapps\common\Fallout 4\Data`; (plugin_lower, local) keying; UFO4P/CFM override overlap check; Coyote plan IDs excluded.
- **CTDA check (conservative):** flagged only null `param1` for known form-param1 functions `GetIsID/GetItemCount/HasPerk/GetStage/GetQuestRunning/GetInCell/HasKeyword/WornHasKeyword/GetIsRace/GetActorValue` (FO4 CTDA 32-byte layout assumed). No deep param-type table, no comparison/run-on semantic validation.
- **OMOD DATA property-form refs:** not fully parsed in this pass (complex property type/value layout; skipped to avoid false positives).

### CTDA signal results

| Total | Handled (UFO4P/CFM) | Unhandled | Unhandled by function |
|---:|---:|---:|---|
| 35 | 2 | 33 | HasPerk 18, GetStage 8, GetIsID 4, GetIsRace 3 |

- **Status:** **signals, not confirmed candidates**. Sample unhandled records include Fallout4.esm SPEL records with `HasPerk param1 is null`. These require manual/xEdit verification to determine if null param1 is intentional engine behavior, an unused/broken condition, or a real bug; also confirm no 92476/Addictol/Necessity overlap and that a scalar/flag fix is safe. No evidence cards drafted from this signal alone.
- **Next:** manual-verify sampled CTDA records; build FO4 CTDA function-param type table for type-aware validation; implement type-aware OMOD DATA form-ref scan; then draft evidence cards only for proven scalar/flag defects.

### CTDA signal manual spot-check (2026-11-24)

- Inspected sample HasPerk/GetStage signals in `Fallout4.esm`: `AbPerkMadScientist` (0004D875), `AbPerkBombBuilder` (0004C94A), `AbPerkMachinist` (0004C947), `AbPerkTinkerer` (0004C941) contain `HasPerk` CTDAs with `param1=00000000` (null perk form) in `==0/==1` comparisons; `INFO 0013B0A0` contains `GetStage` CTDAs with `param1=00000000`. 
- **Assessment:** likely broken/meaningless conditions, but **not actionable with current Coyote RecordFix engine** (CTDA is condition-structure data, not a supported scalar/flag/formptr op in `native/minimal/records.h`; also gameplay-semantic risk). **Do not promote to Batch 3 scalar/flag evidence cards.** Requires dedicated condition-patching engine + careful gameplay review.
