# Coyote bug research — 2026-10-18

This is a development record, not a release feature list. Search absence means no fix was found in this pass; it does not prove no mod exists.

## Searches performed

- `"Fallout 4" "and this bug still hasn't been fixed"`
- `"Fallout 4" "still hasn't been fixed" bug`
- Curly-apostrophe and shortened variants of the same wording.
- Follow-up searches for each specific failure, including Nexus/F4SE/GitHub variants: weapon rack item loss, stuck firing/aim controls, Fire Support, Show No Mercy, movement speed, poison/Perception, PA water radiation.

The exact phrase did not yield a clean, unique Fallout 4 bug report. Broader matches produced the leads below. Old complaints were checked against newer fixes rather than accepted as current fact.

## Accepted native-port scope, implementation pending

### Power armor water radiation

Primary author: LlamaEnjoyer. https://www.nexusmods.com/fallout4/mods/101504

The author reports excess swimming radiation in PA and supplies a spell-based compensation. Their page explicitly seeks a future native correction. Modification and asset use are permitted with credit; sale prohibited; DP allowed. This makes a native port eligible for Coyote under KC's instruction, subject to testing.

Local audit: `necessity\PA_rad_res_fix.esp` edits four Fallout4.esm spells: 00023F1B, 0014F444, 0019A672, 001FE6A3. Each has paired radiation effects and PA-state conditions; the compatibility variant changes magnitudes for Radiation Overhaul. A native implementation must not apply the compensation again when this workaround is already loaded through Necessity. Do not hardcode the author's reported factor into a generic radiation hook before tracing the actual engine path.

Test: dry versus submerged; frame only versus complete armor; the four hazards; Aquaboy/Aquagirl and other immunity; Radiation Overhaul; SERVO; Addictol on/off; existing Necessity workaround on/off. Preserve each mod's intended base radiation.

### Poison/Perception persistence

Primary mod: dphile. https://www.nexusmods.com/fallout4/mods/35376

Modification and asset use permitted with credit; sale prohibited; DP allowed. Native port scope is eligible. Existing mod suppresses Med-X poison resistance in the dangerous state. It does not repair an already corrupted character.

Important newer evidence: https://afktrack.afkmods.com/index.php?a=issues&i=32934 is **Fixed in UFO4P 2.1.8**, not currently unfixed in every setup. It proposes correcting poison effect resistance data. Local Necessity's PerceptionBugFix.esp edits AbFortifyResistPoison MGEF 0004D86B with poison conditions.

Potential engine target: apply/remove symmetry when resistance changes while an attribute debuff is active. This is a hypothesis to trace, not a verified function address or completed fix. Never reset the player's Perception or all temporary modifiers as an automatic repair. Legitimate buffs, stacked poisons, addictions, survival penalties and modded effects must survive. Native port must skip already-corrected data and demonstrate a benefit beyond UFO4P/Necessity.

### Bash/unarmed bonus coverage

Primary author: bigEZchad. https://www.nexusmods.com/fallout4/mods/68962

Modification and asset use permitted with credit; no rehosting as-is, no sale; DP allowed. Credits also name LEXIRULE's Far Harbor perk fixes, which need a separate permission check before using inherited material. Eligible nonnative-port scope, not yet implemented. Some choices reflect perk-description interpretation; do not silently impose balancing changes.

## New-engine-fix research candidates

### Infinite X+ loose weapon mods

https://afktrack.afkmods.com/index.php?a=issues&i=24535

Primary tracker resolution: Can't Fix — Engine Issue. Reporter gives a clean vanilla reproduction using high-level Cybermech eyebots (DLC-relative FormID xx003640), looted laser mods, and repeated installation at a weapon bench. Dropping/retrieving the loose mod changes its behavior. No generic native fix was found during this pass. The report is old; reproduce on OG/NG/AE and check Addictol's current crafting/inventory code before assigning a hook. Do not confuse this with item stack-limit patches or crafting menu performance.

### Attached-object transforms across save/reload

NISTRON author changelog: https://www.nexusmods.com/fallout4/mods/52224?tab=posts
Technical discussion: https://forums.nexusmods.com/topic/10874323-refattach-a-static-object-to-another-with-a-script/

The author documents a framework-local workaround for an engine attachment transform problem. A generic native repair is a candidate, not established absence of all fixes. Reproduce a small parent/child assembly across repeated saves, reloads, parent moves and cell changes. Verify whether serialization, restore order or attachment initialization is responsible. Do not copy framework code without checking the exact grant and inherited assets.

### TranslateTo interrupted by cell unload

Same NISTRON changelog; related discussion: https://forums.nexusmods.com/topic/8103523-is-it-possible-to-conjoin-different-activators-into-a-single-nif/page/2/

Treat separately from save/reload persistence. Reproduce an attached moving assembly unloading mid-translation. Determine the cell-detach and motion lifecycle before changing engine behavior. Keep cancelled translations, persistence and reloaded reference handles correct.

### Single 5.56 ammo physics

https://afktrack.afkmods.com/index.php?a=issues&i=23501

Tracker labels an engine issue involving single-round physics and the shared case/round model. Before accepting a native module, check whether a newer mesh fix solves it cleanly; DLL code is unnecessary if the actual fault is fully repairable as an asset.

## Phrase-search leads not promoted as new fixes

- Fire Support: https://www.trueachievements.com/forum/viewthread.aspx?tid=787133 . A mod called Fire Support Glitch Workaround exists. Its exact source, behavior and permission box still need review. Search results alone do not establish its grant.
- Contraptions weapon racks losing weapons or becoming unresponsive: https://www.reddit.com/r/Fallout/comments/132xfws/ . Weapon Racks Extended/Fixes add supported weapon keywords; BAM adds furniture using the vanilla script. These do not establish a fix for the reported lost-reference state. Keep as a candidate until a minimal reproduction and script audit identify the failure.
- Stuck fire/aim: https://gamefaqs.gamespot.com/boards/164594-fallout-4/74159525 . Several unrelated causes share this symptom. Do not globally re-enable player controls while legitimate scenes need them disabled.
- Refresh/VSync, loading speed, third-person sprint: existing High FPS Physics Fix/Addictol functionality must be checked; not accepted as new Coyote features.
- Mixed keyboard/gamepad detection overlaps Addictol input modules and existing input-switch mods.
- Survival VATS freeze has existing fixes and Addictol's page identifies UFO4P coverage. Not a new uncovered target.
- Jet Script Bug Fix: https://www.nexusmods.com/fallout4/mods/48770 . Existing nonnative fix, permission required; no reuse approved in this pass.
- Addictol itself permits modifications but disallows DP for derivative assets. Research its behavior; do not copy its code/assets into Coyote under an assumption of unrestricted reuse.

## Native compatibility review

Current Addictol source: https://github.com/Dear-Modding-FO4/Addictol
CommonLibF4RD documentation: https://github.com/Zzyxz/CommonLibF4RD

No hook offsets, signatures, ABI layouts, binary safety or universal compatibility have been verified yet. No compiled output exists. A C++ toolchain and an approved current SDK strategy are required. Native counterparts and permission status must be rechecked at implementation/release time.

## Later survey corrections

The completed inventory located receipt-verified LLVM 20.1.8 under the F4SE-Vibe tools folder. Windows SDK/MSVC standard-library prerequisites remain missing. No compiler executable was run.

NISTRON permits unmodified script reuse only while requiring its framework master; other modifications need written permission. A generic original engine repair may be researched, but its framework scripts are not approved for copying here. Original SUP is Nexus 55419, not the 17295 URL in a local license file. The current SUP AE fork acknowledges missing upstream authorization, so a local MIT label is insufficient for reuse.

Official F4SE GameData.h and Serialization.cpp reinforce the byte-index/FE/FF limitations: https://github.com/ianpatt/f4se/blob/master/f4se/GameData.h and https://github.com/ianpatt/f4se/blob/master/f4se/Serialization.cpp . No working full-slot cap lift was found in this pass.


## Further search and approved intake

See EXPANSION-2026-10-18.md for LaserMusket, dialogue focus, moon motion, terrain and debris research; approved six-file intake; and the failed patch-site verification gate. Nothing in this pass establishes a working additional fix.

KC supplied category filter: https://www.nexusmods.com/games/fallout4/mods?categoryName=Bug+Fixes&excludedTag=Translation
The modern filtered page could not be opened by the page reader; category-specific indexed searches and primary individual pages used as fallback. Translation titles excluded from candidate selection.


## Latest Coyote implementation and survey delta
Guarded InWaterPickup native source now exists, opt-in/default off, with exact24-byte evidence from the actual installed1.11.240 executable. Six static checks passed; no compilation or game test, no DLL. Earlier221 reference-file blocker is resolved for this240 patch site only.36 additional primary mod pages reviewed in BROAD-SURVEY-2026-10-18.md;10 forum leads and competitor checks in VANILLA-BUG-LEADS.md. New original-research priorities include third-person companion revive state, permanent caution and wire-spark cleanup. Existing WSB workaround means sparks must not be described as globally unaddressed.

2026-10-18 cross-project triage: GLOSS Railroad slot loss and malformed CREST Lyon OMOD DATA repaired in separate review plugin. Custom mod/merge issues, not evidence of vanilla/DLC/CC bugs. No DLL module added; Coyote compiled count remains one default-off AE240 development fix, game validation pending.


### 2026-10-19 additional performance/asset-free intake

Primary Nexus pages: Creation Engine Tweaks106544 advertises rusty-face, loose-file/PEX/texture and RTTI features, including limited AE240 coverage. Its modification/assets require permission and DP reuse is forbidden: no source/assets copied, no performance claim inherited. Garden of Eden74160 also restricts modification/assets; public functionality descriptions do not grant reuse. Papyrus Compiler Patch44959 is a compiler-tool reference, not a game fix to fold into Coyote; restricted reuse and not downloaded/executed. These findings reinforce competitor/hook review before independent implementation, rather than assuming no fix exists. URLs deduplicated in Links.
