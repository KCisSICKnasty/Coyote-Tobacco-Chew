# Coyote candidate expansion — 2026-10-18

Author: kcissicknasty. Research and source intake; no additional working DLL modules claimed.

| Candidate | Permission finding | Decision and next evidence |
|---|---|---|
| [LaserMusket NeverEnding Fix, 87257](https://www.nexusmods.com/fallout4/mods/87257), psydel | Nexus permits modification, upload and asset use with credit; no sale; DP allowed. F4SE Team and Nukem9 credits retained. | Strong candidate. Carry N fusion cells, crank k where 0<k<N, fire a NeverEnding musket: compare consumed cells against k. Local source explicitly lists OG163, NG984, AE191 and AE240. Audit Addictol code before selection; targeted searches found no explicit inclusion, which does not prove absence. |
| [Dialogue Freeze Fix, 105887](https://www.nexusmods.com/fallout4/mods/105887), tryname | Modification/assets restricted; DP allowed does not grant reuse. | Independent research only. Page identifies overlays taking input priority from DialogueMenu. Reproduce with affected overlays, record menu ownership and restore priorities at dialogue end. Preserve LooksMenu, photo mode, console, wheel and other intentional modal input. No copied source selected. |
| [Moon Motion Fix, 108653](https://www.nexusmods.com/fallout4/mods/108653), Antonix35 | Nexus modification/assets restricted; DP forbidden. Older [Moon Rotation Fix, 80005](https://www.nexusmods.com/fallout4/mods/80005) also restricted despite an MIT-labelled repository. | Existing DLL already solves this. No reuse under KC's conservative permission policy. Independent investigation only after confirming demand and overlap. |
| [Smooth Terrain F4SE, 107705](https://www.nexusmods.com/fallout4/mods/107705), intotherough | Author allows use subject to original author's licence; original grant still needs tracing. | Defer: visual enhancement, not baseline bug fix. Rendered terrain changes while collision stays vanilla; unsuitable default for a universal stability mod. |
| [FlexRevive](https://github.com/andrewjc/FlexRevive), andrewjc | Repository has LICENSE.txt, but its contents could not be verified through the available page reader. No grant established. | Existing native weapon-debris replacement lead, not an unfixed claim. Author reports CPU simulation replacing Flex imports. Need licence, runtime support, original NVIDIA dependencies, crash compatibility and performance review. Not downloaded or incorporated. |
| [Cap Send Enable, 79566](https://www.nexusmods.com/fallout4/mods/79566), psydel | Open modify/assets/upload with credit, no sale, DP allowed; survey finding. | Optional convenience feature, not a baseline bug fix. Do not inflate the core fix count with it. |

## Confirmed overlap exclusions

[Add FFFF Fix, 77965](https://www.nexusmods.com/fallout4/mods/77965) and [Drop 7FFF Fix, 79623](https://www.nexusmods.com/fallout4/mods/79623) are explicitly credited in [Mentats, 91565](https://www.nexusmods.com/fallout4/mods/91565), which is incorporated into [Addictol](https://github.com/Dear-Modding-FO4/Addictol). They are not new Coyote candidates.

## Approved source intake

KC explicitly approved six exact files totalling 513,017 bytes. All were downloaded, size checked, SHA256 recorded and safely extracted. See authorized-downloads.json. Archives remain in F:\Claude\backup\Coyote Tobacco Chew - Authorized Native Downloads; source and reference binaries are under source-mods. No payload was executed or installed.

The three admitted source studies are In Water Pickup Fix 95150, Fix Radio Subtitle 93057 and Unscaled Movement 106785. All retain psydel credit and the exact grant scope. Radio's upstream MCM interface must not become a silent new requirement: assess a native INI-only adaptation. Movement contains gameplay choices and belongs off by default unless the relevant module is explicitly selected and validated.

## Patch-site evidence

in-water-runtime-bytes.json records read-only PE metadata and site bytes. Local Fallout4_AE.exe is 1.11.221.0, not 1.11.240.0. The source does not provide a 221 water-pickup address. Local OG file bytes at upstream RVAs do not resemble the expected live instruction and may reflect a packed executable. These files do not establish live patch safety. Do not copy upstream blind SafeWrite32 calls into Coyote. Verify live/unpacked instructions, exact runtime, executable section bounds and expected operand bytes; skip unknown/conflicting sites and detect standalone plugins. No downloaded executable was run for this inspection.

## CCCCC scope

CCCCC remains an independent active project. Its Creation-specific packages include weapon, power armor, backpack and settlement fixes. A folder's presence does not establish third-party reuse permission. Inventory is in the cleanup catalog. Select an individual data/engine failure, establish the precise permission chain, and resolve its CC plugin by filename only when installed. No base-game path may depend on owning the AE CC Bundle. Do not distribute Bethesda's original CC assets or hard-code full load-order FormIDs. No CCCCC asset has been incorporated yet.

## Quality gates for a must-have release

Every enabled fix needs a reproducible failure, a measured correction, exact permission provenance, runtime coverage and a conflict test. Test vanilla, Addictol, Necessity/UFO4P, the standalone original fix and SICKnasty Suite profiles. Log applied, disabled, already fixed and incompatible outcomes once per module. No unsupported runtime, unknown patch site or already-corrected record is patched speculatively. Experimental modules remain disabled. No completed DLL or ESP-limit lift exists at this stage.
