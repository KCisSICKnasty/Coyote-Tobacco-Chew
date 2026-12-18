# 47-Plugin Full-Slot Overflow Plan (2026-12-17)

Source audit: `research/LOADORDER-AUDIT-2026-12-12.txt` (UTF-16LE, generated 2026-12-12).

## Summary

| Metric | Count |
|---|---|
| Active plugins | 2,601 |
| Light-flagged (ESL/FE) | 2,300 |
| Full-flagged (ESM/ESP) | 301 |
| Available full slots | 254 |
| **Over the ceiling** | **47** |
| Promotable now (ESL-flag only, no compaction) | 23 |
| Fixable by FormID compaction | 133 |
| Permanently ineligible | 145 |
| Short after ESL promotion only | 24 |
| **Short after promotion + 24 compacted** | **0** |

## Phase 1: Promote All 23 Ready-Now Plugins (23 Slots Recovered)

These plugins require no FormID compaction. Flag them ESL (header `0x200`) outside Coyote Tobacco Chew using xEdit or your ESL-flagging workflow. Keep backups and verify no dependent plugins hardcode raw FormIDs (since their FormIDs do not change when flagging an already-in-range plugin).

| # | Plugin | New Records | Highest Local ID |
|---|---|---|---|
| 1 | `ITOAdvancedUpgrades.esp` | 0 | — |
| 2 | `BobbleGirl.esp` | 0 | — |
| 3 | `T6M_LaserCannon.esp` | 574 | `0x82C` |
| 4 | `LooksMenu.esp` | 0 | — |
| 5 | `GeneralAtomicsMrGutsyGuards.esp` | 0 | — |
| 6 | `NPCs Use Items.esp` | 25 | `0xFAA` |
| 7 | `Anchorage Power Armor.esp` | 12 | `0x80B` |
| 8 | `East Coast PA.esp` | 6 | `0x805` |
| 9 | `LyonsT-45.esp` | 3 | `0x802` |
| 10 | `ImmersiveAnimationFramework.esp` | 313 | `0x945` |
| 11 | `Crimsomrider's Accessories.esp` | 481 | `0x9E4` |
| 12 | `Karma_Pickups.esp` | 7 | `0x806` |
| 13 | `[ARRETH] FGEP-DE NoKnockDown.esp` | 0 | — |
| 14 | `T6M_BFF_RifleGrenades.esp` | 0 | — |
| 15 | `Tactical Flashlights - Settings.esp` | 0 | — |
| 16 | `CWHuntingShotgun.esp` | 233 | `0xF32` |
| 17 | `Crows&Creatures_V1.esp` | 4 | `0xF9C` |
| 18 | `ValiusHDTextures2K.esp` | 0 | — |
| 19 | `NMC Bundle HIGH.esp` | 0 | — |
| 20 | `FALLOUT4WT.esp` | 247 | `0xD0F` |
| 21 | `CWAuto5.esp` | 275 | `0xFA6` |
| 22 | `Eli_NukaPatch.esp` | 2 | `0xF9A` |
| 23 | `LOST Audio Tweaks.esp` | 7 | `0x817` |

**Note on `LooksMenu.esp` and `NPCs Use Items.esp`**: verify neither has F4SE/Papyrus `GetFormFromFile` lookups expecting a full slot before deploying.

## Phase 2: Compact 24 Lowest-Risk Plugins (24 Slots Recovered)

After Phase 1, **24 full slots** remain over the 254 ceiling. Only **24 of the 133** compactable plugins need FormID compaction + ESL flagging.

The candidates below are sorted by lowest `remap` count (fewest FormIDs changed) and high `spare` ESL headroom. Compact in xEdit (`Compact FormIDs for ESL`), update any dependent patches/scripts/INIs/SPID/RobCo references, and test save/load stability.

| # | Plugin | Remaps Needed | Spare ESL Slots |
|---|---|---|---|
| 1 | `CK-Critical Chance.esp` | 1 | 2,047 |
| 2 | `CSEPLoadedBasesRepPatch.esp` | 1 | 2,048 |
| 3 | `LoadedBasesFSDPatch.esp` | 1 | 2,048 |
| 4 | `ASmallAdditionPenguinCom00VoicePatch00.esp` | 1 | 2,048 |
| 5 | `Conspiracy-eXoPatch-DialogueEdits.esp` | 1 | 2,048 |
| 6 | `LaserDesignatorA10Addon.esp` | 1 | 2,040 |
| 7 | `tank_PA.esp` | 1 | 1,804 |
| 8 | `RobCoMOUSE.esp` | 2 | 2,047 |
| 9 | `MoleRatLady.esp` | 2 | 2,048 |
| 10 | `Faded Glory - Soundtrack Expansion.esp` | 2 | 1,968 |
| 11 | `ThanaFarts.esp` | 3 | 2,042 |
| 12 | `MojaveBrotherhood.esp` | 3 | 2,042 |
| 13 | `Pnoxi_Power_Armor_Stations.esp` | 3 | 2,040 |
| 14 | `HunterAndHunted.esp` | 3 | 2,046 |
| 15 | `FirstStepAbernathy.esp` | 4 | 2,048 |
| 16 | `Mobius_LegionPA_T45.esp` | 4 | 2,003 |
| 17 | `T6MM72Law.esp` | 4 | 1,804 |
| 18 | `WmkActiveEffects.esp` | 5 | 2,047 |
| 19 | `Flashy_CrimeAndPunishment_Kidnapping_Addon.esp` | 6 | 2,048 |
| 20 | `CWPointLookoutDoctor.esp` | 6 | 2,048 |
| 21 | `SpadeArmor.esp` | 7 | 2,048 |
| 22 | `cVc Dead Wasteland 6 DLC2.esp` | 7 | 1,954 |
| 23 | `FieldXP.esp` | 8 | 2,043 |
| 24 | `SettlementMenuManager.esp` | 9 | 2,048 |

**Caution on `SettlementMenuManager.esp`**: if any scripts or DLLs reference SMM FormIDs directly, swap it for the next lowest-risk candidate from the 133-plugin group in `LOADORDER-AUDIT-2026-12-12.txt`.

## Alternative: Merging via `MERGEnasty`

For any plugins in Phase 1 or Phase 2 that contain only static overrides, armor/weapon patches, or small compatibility patches (or if avoiding FormID compaction on a specific plugin is preferred), merging a cluster of small plugins into a single ESL-flagged patch plugin via `MERGEnasty` recovers the same full slots while keeping individual plugin logic consolidated.

## Why 145 Plugins Remain Permanently Full

| Reason | Count |
|---|---|
| Adds `CELL` records | 85 |
| Master file (`.esm` / ESM-flagged) | 42 |
| Local ID conflict / out of range | 9 |
| Exceeds 4,094 new records (`5251`, `7632`, `377784`, `10564`, `4830`, `4133`, `4852`, `5605`, `5256`) | 9 |

*(Note: 2026-12-12c reverted the experimental `LightPromotion` patch in `coyotetobaccochew.dll` (33,792 B, `8BA07757...`) at KC's direction; the engine's native `AddCompileIndex` at `0x2E6DC0` uses `movzx edx, al`.)*

## Execution Checklist

1. Back up the active MO2 profile `plugins.txt` and `loadorder.txt`.
2. Flag the 23 Phase 1 plugins as ESL in xEdit (check `LooksMenu.esp` and `NPCs Use Items.esp` first).
3. Compact FormIDs + ESL-flag the 24 Phase 2 plugins in xEdit, prioritizing the 1-remap patches first.
4. Re-run the load-order audit script and confirm `full flagged <= 254` and `over the ceiling: 0`.
5. Launch AE `1.11.240`, load a test save, and verify no missing meshes, broken scripts, or orphaned FormIDs.
