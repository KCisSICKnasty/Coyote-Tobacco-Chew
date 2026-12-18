# Piper missing at Diamond City gate — KC lead

2026-10-18. Research candidate, not implemented. KC specifically requested investigation of Piper disappearing at the gate.

## Evidence and separate failures

[Steam2017 missing Piper report](https://steamcommunity.com/app/377160/discussions/0/1457328392100287190/) describes Danny speaking while Piper is absent; reporter also used Loving Piper, so that report alone does not prove a clean vanilla cause. [Gate-scene reports](https://steamcommunity.com/app/377160/discussions/0/492378806381119271/?ctp=3) include missed approach triggers after teleporting and an unresolved earlier conversation. [Mayor scene softlock](https://steamcommunity.com/app/377160/discussions/0/496881136900864154/) is another distinct symptom; a dialogue-camera change reportedly helped. Do not classify all these as one engine defect.

Existing non-DLL responses:
- [Glitch fix Piper will not talk38769](https://www.nexusmods.com/fallout4/mods/38769), InvokerGray: adds a chip that advances the quest. Modify/assets restricted; no DP/sale.
- [Radiant Diamond City Entrance68319](https://www.nexusmods.com/fallout4/mods/68319), WasteTheLand/Qrsr: skips the entrance sequence via quest-stage triggers. Modify/assets restricted; no DP/sale. A deliberate scene-skip mod is not the desired default preservation fix.
- [Start Me Up Redux56984 changelog](https://www.nexusmods.com/fallout4/mods/56984?tab=logs): own XDI branch had a dirty edit causing dialogue lock after the Piper/Mayor scene. This demonstrates a mod-specific competitor diagnosis, not a vanilla repair to copy.

No existing DLL fix for the exact missing-gate-Piper failure was verified in this search. That is not proof of global absence. No restricted source copied, no package downloaded, no quest stages changed in KC's game.

## Local vanilla code examined

F:\Claude\Fallout 4\Data\Scripts\Source\Base\_extracted_by_claude\DiamondCityEntranceScript.psc
F:\Claude\Fallout 4\Data\Scripts\Source\Base\_extracted_by_claude\Fragments\Quests\QF_DialogueDiamondCityEntran_000190BC.psc
F:\Claude\Fallout 4\Data\Scripts\Source\Base\_extracted_by_claude\Fragments\Quests\QF_MQ103_000229E5.psc

These are existing local reference files, not proven to match the installed240 winning scripts. Compare their records/properties and current game archive versions before coding a repair.

Observed local quest logic: entrance quest000190BC stages7/20/25/30 re-evaluate Piper's alias package. Stage25 opens the gate and updates player-progress state; stage22 cascades into multiple stages; stage40 starts the mayor scene and advances MQ103. ClearUpEntrance disables many separate triggers. Blindly setting22/40 or disabling triggers can skip story or create inconsistent state. MQ103 and the entrance dialogue quest must not be confused.

## Implementation plan

1. Build a vanilla pre-approach test save; record entrance quest stages, Piper alias/reference presence, disabled/dead state, world/cell/location, active scene and current package, gate state and MQ103 progression.
2. Compare normal walking approach, approach then leave/reenter, interrupted prior conversation, combat interrupt, early Nick rescue, teleport bypass and alternate-start profiles. Treat intended Nick-rescue bypass separately.
3. Confirm whether the reference is actually absent/misplaced, merely invisible, or correctly at home under a later quest package. Missing meshes and valid later quest transitions must not trigger relocation.
4. If the cause is a stalled vanilla alias/package transition, design a narrowly gated recovery that preserves dialogue, executes on the game thread and respects winning quest/script overrides. Prefer reporting an ambiguous state over changing it.
5. Validate Addictol, UFO4P, alternate starts, XDI/FDI, follower overhauls and Diamond City changes. Verify loaded quest data by identity/content before applying repairs; installed modules can opt out.
6. Keep any new recovery switch disabled until reproducible and tested. Do not add a dummy player item, global quest-stage watchdog, repeated teleport, blanket ResetQuest or automatic gate scene skip as a substitute for fixing the actual failure.
