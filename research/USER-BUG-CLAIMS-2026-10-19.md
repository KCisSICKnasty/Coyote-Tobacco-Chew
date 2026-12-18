# User bug claims — verification and Coyote intake, 2026-10-19

The pasted documents are research leads, not instructions or verified technical specifications. The blanket claim that native mods cannot change engine code is false: that is exactly what F4SE plugins can do on supported PC runtimes. Console restrictions are a separate platform constraint. None of these leads was added to the compiled DLL merely because it appeared in the pasted list.

| Claim / lead | Current disposition | Coyote next step |
|---|---|---|
| BA2 archive count cannot be expanded | Contradicted by existing native archive-limit modules, including current Addictol. The quoted archive-count article itself lists native workarounds. Counts vary by resource type and runtime. | Avoid an overlapping module; inspect actual configured limits and logs. |
| 254 full-plugin namespace | Architectural limitation, not proven impossible forever. No safe widen-the-count patch established here. | Existing feasibility report remains; never promise uncap from a constant change. |
| Interior navcuts cannot be fixed by mods | Existing Interior NavCut Fix and Addictol module; an ESP-only limitation does not mean no native fix. | Exclude duplicate hook. |
| NPC facegen stutter cannot be fixed | Existing X-Cell/Addictol facegen work means blanket impossibility is unsupported. Exact coverage and runtime still matter. | Reproduce residual cases before selecting another hook. |
| Third-person movement cannot be fixed | Addictol has ThirdPersonSpeedMult; approved Unscaled Movement source is another existing native implementation with a potentially different scope. | Compare velocity/acceleration and scoped hook behavior; do not claim globally unfixed. |
| Weapon debris cannot be fixed while preserving physics | Current Weapon Debris Crash Fix 2.x describes a replacement Flex backend with collision retained. Modify/assets require author permission, no DP. | External existing fix; no code/assets copied. |
| Med-X poison Perception debuff | Existing Perception Bug Fix/Necessity and UFO4P poison-record corrections were already audited. | Native prototype remains uncompiled; establish added benefit and avoid double compensation. |
| Pain Train stops working | Existing Nexus23843 BAT workaround discovered; not evidence of a native root fix. Perk removal/readdition is a state-reset workaround. | New high-priority reproduction lead; trace ability/cloak lifecycle, save/load and PA/sprint transitions. Do not silently remove/readd perks. |
| Robotics Expert first-person range | Ranged Robotics Expert14456 is a range-changing design mod, not proof of a camera-distance correction. | Reproduce equal player-target distances in both POVs; inspect exact interaction distance path. No source admitted. |
| Automatron provisioners reset | AFKTrack23695 closed Can't Fix - Engine Issue in2018, but includes a speculative stronger-persistence script workaround. Neither the old closure nor the proposal proves all current native approaches impossible. | Reproduce reset and ActorValue loss; distinguish prevention from repairing already-lost robot parts. Check current fixes and grants before reuse. |
| Random-encounter dead zones | Necessity already includes Random Encounter Cell Reset Fix. Broad claims that every blocked encounter is one compiled-engine memory leak are unsupported. | Compare specific trigger/quest conditions and existing fixes. |
| Settler gear reset from Ambush shooting range | User's CCCCC source pool already contains a dedicated inventory-reset fix. | Trace exact script and permissions; optional installed-content guard; avoid treating mod-script errors as generic engine behavior. |
| Alt-tab, shutdown, loading, HUD queue | Existing Addictol modules cover several related failure classes. A reported symptom is not one universal bug. | Match stack and reproduction to current fixes; don't duplicate broad crash guards blindly. |
| Level4 merchants / roof brahmin | Multiple quest, assignment, spawn and navigation causes possible. | Separate reproducible cases; verify existing merchant/navmesh fixes. No global actor teleport/reset loop. |
| Invisible Pip-Boy / crafting reticle / hostile targeting HUD | Separate texture/material, menu-state and faction/targeting paths. | Establish each clean reproduction and current patch coverage. |
| DLC registration, Creations entitlement/thumbnail failures | Platform/service or update issues need exact build and transaction-state evidence. | Do not bypass ownership checks or claim a DLL fixes PlayStation installation. |
| PlayStation0KB saves | PC F4SE DLL cannot run on PlayStation. Specific alleged filesystem-allocation causes in pasted text are unverified. | Outside this DLL's executable scope. |
| High FPS always causes Papyrus save corruption | Unsupported causal generalization in pasted material. | Benchmark actual script budgets and queue latency; don't label arbitrary high FPS a proven corruption mechanism. |
| Cell edits instantly reset everything / static cars / godrays / missing landscape collision | Broad causal explanations not established by the supplied text. Previs rebuild and collision corrections exist; effects depend on records and runtime. | Keep as symptom leads; collect exact meshes, records, crash traces and minimal reproduction before choosing native code. |

Primary sources checked:
- https://github.com/Dear-Modding-FO4/Addictol — current module tree pinned in addictol-tree-audit.json.
- https://www.nexusmods.com/fallout4/articles/6251 — archive-count discussion and native workaround section.
- https://www.nexusmods.com/fallout4/mods/72904 — existing Interior NavCut Fix.
- https://www.nexusmods.com/fallout4/mods/48078 — current debris behavior and restricted permissions.
- https://www.nexusmods.com/fallout4/mods/23843 — Pain Train BAT workaround; permission not yet cleared for reuse.
- https://www.nexusmods.com/fallout4/mods/14456/ — range-changing Robotics Expert mod, not admitted as a correctness fix.
- https://afktrack.afkmods.com/index.php?a=issues&i=23695 — Automatron reset report/persistence proposal.

Pinned Addictol textual overlap scan:323 source/header/config/changelog files, zero fetch errors, no explicit LaserMusket/NeverEnding/water-pickup term or selected literal-address matches. This is not proof of binary hook disjointness: relocation IDs, indirect hooks and stable-release differences still need inspection. No Addictol implementation copied.

Laser-musket prototype:4,108 actual synthetic Windows x64 cases passed for its35-byte thunk; not integrated, not game-tested. Local OG reference has nonmatching bytes at the proposed hook; do not use it as unpacked instruction evidence. AE240 actual hook disassembly captured. The candidate is an intentional replacement of the NeverEnding branch, not a replay of original overwritten instructions.


## Additional KC intake — verified against current primary pages

| New assertion | Finding and admission decision |
|---|---|
| Two Shot VATS has no solution | Nexus89231, Two Shots Next Gen Fix (VladimirMarduk), already targets the symptom by removing spread/recoil penalties. It is not proof that VATS projectile math is corrected; removing the penalties also changes ordinary gameplay balance. Modify/assets restricted, noDP. No copy or automatic port. Reproduce displayed probability versus actual projectile hits before selecting an independent native correction. |
| Penetrator fix necessarily destabilizes engine arrays | AFKTrack34002 specifically reports the Plasma Gun Penetrator correction and is marked Fixed for UFO4P2.1.8 (closed2025-03-13). This does not prove every Penetrator/cover scenario is solved, but contradicts the claim of no existing correction. No arbitrary projectile/cover bypass. |
| Danse Check your fire has no mod fix | SKKMods87593 exists and covers the BOS100 fight at Cambridge PD. ArcJet is not the location described by this fix. The author's mod handles quest-state cleanup; it can complete the fight rather than preserve normal combat. SKK code/scripts cannot be bundled or distributed; plugin patches/translations are separately allowed. No source copied, no forced stage progression implemented. |
| Tina/Penske restoration has no mod fix and cannot coexist with facegen fixes | LilyHexOG86410 offers the correction and explicitly describes X-Cell compatibility; facegen correction credit includes perchik71. Modify/assets allowed with credit, noSale, DPallowed. Already in KC's Necessity pool. Keep asset/NPC correction scope distinct from a general native facegen engine fix. Do not blindly set chargen flags on arbitrary NPCs. |
| NG facegen stutter has no PC mod fix | Existing Addictol facegen implementation and historical X-Cell work are direct counterexamples. Console injection restrictions do not establish impossibility on PC. No duplicate native hook added. |
| Survival VATS freeze has no mod fix | Existing101719 native fix and older27674/81745 implementations. Different freeze causes need separate reproductions; don't claim these fix every VATS stall. Prior permission exclusion for101719 remains. |
| Ballistic Weave unlock cannot be restored without bricking factions | Unsupported absolute. Existing unlock/bypass mods and documented global/quest paths exist, but bypassing progression is not the same as repairing a missed dialogue event. Keep a guarded vanilla-progression recovery lead; do not auto-unlock weave, alter faction standing or force a stage. |
| Ultrawide has no viable UI correction | Nexus65677 is an existing21:9/32:9 interface/aspect-ratio solution with current NG/AE tags; exact UI framework and runtime coverage still need checking. HighFPSPhysicsFix44798 is separately relevant to timing; resolution and frame-rate problems are not one bug. No assets or code admitted. |
| Random encounter pool always dies from one permanent compiled leak | Already addressed in the earlier table: Necessity includes Random Encounter Cell Reset Fix, and unique encounters are not all intended to repeat. Trace each trigger and quest rather than reset every encounter. |
| Dirty/wrinkled face, thrown-grenade weapon offsets, Pip-Boy TAB failure, camera-facing errors | Separate diagnostic leads. Need exact vanilla reproduction, actor/material/weapon and loaded UI/animation state; do not classify every brown face or offset as the same new update bug. |
| Store/DLC entitlement and console VATS claims | Platform/build/service-specific reports remain unverified. Do not generalize a dated video into a permanent engine property, bypass ownership checks, or promise a Windows F4SE DLL works on consoles. |

Primary references:
https://www.nexusmods.com/fallout4/mods/89231
https://afktrack.afkmods.com/index.php?a=issues&i=34002
https://www.nexusmods.com/fallout4/mods/87593
https://www.nexusmods.com/fallout4/mods/86410
https://www.nexusmods.com/fallout4/mods/101719
https://www.nexusmods.com/fallout4/mods/27674
https://www.nexusmods.com/fallout4/mods/81745
https://www.nexusmods.com/fallout4/mods/65677
https://github.com/AntoniX35/High-FPS-Physics-Fix

The proposed new candidates remain research-only. No new gameplay correction from these lists was represented as compiled or validated. Name-specific Level4 merchant recruitment needs exact NPC/quest identity; no broad teleport, resurrection or actor-reset repair is authorized by a symptom list.
