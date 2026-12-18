# Endorsement search continuation — 2026-10-18

KC supplied:
- https://www.nexusmods.com/games/fallout4/mods?keyword=f4se&sort=endorsements
- https://www.nexusmods.com/games/fallout4/mods?keyword=fix&sort=endorsements

Both exact listing URLs were inaccessible through the web reader. Search-index discovery was used instead; no claim of traversing the endorsement ranking or reviewing every listing.

Primary Nexus search results checked:
- 101719 VATS Freeze Fix - F4SE: existing native Actor.EquipItem-related freeze fix; modification/assets require permission; DP allowed does not grant reuse. This corrects any suggestion that the VATS freeze only has script fixes. No copying. Independently establish scope before classifying any remaining VATS report as unfixed.
- 106752 Fallout4.exe Process Icon Fix: existing native cosmetic correction; restricted modification/assets and no DP. Exclude reuse and low priority for gameplay bug work.
- 65210 Uneducated Reload: partial reload adds one round, a gameplay realism choice rather than an established vanilla correctness fix. Modification open but DP forbidden. Exclude core.
- 77965 Add FFFF Fix: psydel open modify/assets with credit, no sale, DP allowed; already covered by Addictol. Exclude duplicate hook.
- 79832 Merged Loot: psydel open modify/assets with credit, no sale, DP allowed; FO76-style nearby container UI feature. Exclude fixes-only scope.
- 14601 Place In Red: open modify/assets with credit, no sale, DP allowed, inherited credits apply. Workshop placement features excluded; ConsoleNameFix subfeature only a research lead requiring standalone/Addictol overlap audit.
- 105868 Scaling Flag Remover AE: restricted modification/assets, no DP; removes NPC scaling, a balance choice. Exclude.
- 106521 Outfit Redress Fix AE: previously reviewed, restricted reuse. No new admission.
- 83433 Magic Effect and Spell Engine Fixes: indexed files list v3.2 supporting AE240. Existing native competitor; previous permission audit applies. Not an unfixed-bug claim.
- 69096 MGEF Condition Bug Fix: modification box open but asset use restricted and DP forbidden; Addictol overlap. Exclude.

No downloads, installations, copied source, or changes to the development DLL in this research pass. Search snippets are discovery evidence; full exact applicable grants must be captured before admitting any source.

Continuation: Fix Camera Clipping 93910 (hyperbx) primary page permits upload/modify/assets with credit and DP/sale; source explicitly GPLv3. Author tested OG163/NG984/AE137, not an AE240 test claim. Source uses a function hook for camera FOV near-plane correction; implementation must retain GPL obligations if adapted, validate projection behavior, standalone detection and high-FOV sun bloom regression. Source: https://github.com/hyperbx/Code-Mods/tree/main/Games/Fallout%204/FixCameraClipping . No source download or copying into Coyote. Addictol's camera-related entries do not establish exact hook disjointness; source-level overlap audit remains.

Reload Fix 68931 (VG/Buravo) is OG163-only, restricted modify/assets, no DP. Fixes POV reload restart by restricting POV switches, optional sprint restriction. Distinct from reload-speed AV reset; no reuse. Community Fixes Merged 74945 inherits individual source permissions, DP varies, and removed script VATS fix after UFO4P integration; not a blanket cleared source.

Approved radio source93057 audit: four hook sites (distance, radio scene, long/wide subtitle events), runtime-specific register setup and game structures; upstream modActive does not itself gate the two HUD hooks. Port should independently gate HUD behavior, validate exact runtime struct layouts/target bytes, null-check reference/extra-data/item pointers, preserve unrelated dialogue priority, and stage all hooks before committing any. No radio hook compiled yet.
