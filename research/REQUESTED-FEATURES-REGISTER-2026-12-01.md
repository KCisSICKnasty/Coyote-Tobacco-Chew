# Coyote Tobacco Chew - every requested feature and mod (register, 2026-12-01)

KC asked (2026-12-01): "Look for all requested features and mods to merge into Coyote Tobacco Chew."
Sources swept: REQUESTED-SOURCE-POOL.md (190 Necessity/CCCCC titles), research/fix-register.json, TRIAGE-2026-11-01.md, KC-PRIORITY-SYMPTOMS.json, all research/INTAKE-*.md, RECONCILIATION-2026-11-24.md, LINKS.md Coyote lines, CURRENT-CHECKLIST.md item 13, memory scope notes.

Standing rules applied: DLL + INI only (no plugin, no BA2, no meshes/scripts). Never port Addictol; skip what it covers. Coexist with UFO4P, CFM, Necessity. No-grant sources are inspiration only. GPL code needs a GPL decision from KC before it enters a DP mod. New requirements need KC's OK.

## A. In the build now

| Module | INI key | Default | Source / credit | Status |
|---|---|---|---|---|
| In-water pickup | Fixes/InWaterPickup | 0 | psydel 95150, F4SE Team, Nukem9 | AE221/AE240 byte-verified; synthetic tests only |
| Laser Musket never-ending | Fixes/LaserMusketNeverEnding | 0 | psydel 87257 | AE240 only; synthetic tests only |
| Quest Marker Limit Fix | Fixes/QuestMarkerLimitFix | 0 | StEdmundCool 110916, MIT | AE221/AE240; 127-marker safety unproven |
| Record fixes (16 groups, 69 ops) | RecordFixes/* | 13 on, 3 off | CTM original sources per author grant, independent where no grant | Guarded vanilla-value writes; layouts verified for AE only |

Removed from this build: PowerArmorThirdPersonAiming. It was an empty scaffold with no verified site; shipping a switch that does nothing is misleading. Research stays in POWER-ARMOR-THIRD-PERSON-AIMING.md.

## B. Ready to build next (permission is clear, engine-level, no Addictol overlap found)

| Lead | Licence | What it would add | Blocker |
|---|---|---|---|
| RuntimePrevisBreaker (eblettry, GitHub, v1.4.5) | MIT | Previs off only in cells broken by scrapping, co-save list | Needs co-save serialization and cell hooks; big port into the no-CRT target. Also a WPCLI/FYI candidate. |
| HUD Messages Fix behaviour (110891, Victor389) | Archive has no grant | Workbench/inspect clearing HUD messages and sticking the "animating" flag | Clean-room only: find the call in our own Fallout4.exe, verify per runtime. Their binary stays quarantined. |
| Long Loading Times Fix 73469 | MIT source | Loading-screen pacing | Overlaps High FPS Physics Fix loading features; check first. Ties to KC's slow SSD load symptom. |
| MentatsF4SE (bransfl, 91565) | MIT | Assorted engine fixes | Per-fix overlap check against Addictol (Addictol bundles Mentats, so most will be skips). |
| PA water-radiation correction (101504, LlamaEnjoyer) | Open, credit, DP OK | Engine math for PA water rads | Necessity has a workaround; must not double-compensate. |
| Poison attribute restore (35376, dphile) | Open, credit, DP OK | Apply/remove symmetry | UFO4P 2.1.8 fixes vanilla records; prove native benefit first. |
| Bash/unarmed coverage (68962, bigEZchad) | Open, credit, DP OK | Perk coverage | Far Harbor edits need their own permission check; some choices are balance. |
| RobCo tweaks: Automatrons Attack Robots, Cats Give Happiness | KC OK 11-01 | Record edits, default off | Not yet generated into record_fixes.h |

## C. KC priority symptoms (independent research, no module yet)

Pip-Boy TAB latch, slow SSD interior loads, dialogue turn-facing (73722 is no-grant: inspiration only), slow exit (Addictol SafeExit overlap unresolved). Rules: no forced exit, no blanket control reset. Acceptance tests are in KC-PRIORITY-SYMPTOMS.json.

## D. Research candidates (bug reports, no code chosen)

loose_mod_infinite, refattach_restore, translate_unload, ammo_physics, weapon_rack_loss, companion_revive_3p, vertibird_caution, wire_spark_lifetime, automatron_reset, modal_focus_ae, piper_diamond_city_gate (KC priority), two_shot_vats_accuracy (restricted workaround), danse_bos100_recovery (restricted script fix), esp_namespace (full-plugin limit lift; feasibility only, FULL-PLUGIN-LIMIT-FEASIBILITY.md). Plasma penetrator: UFO4P already fixes it, do not duplicate.

## E. Tools / diagnostics KC linked for Coyote (not modules)

110975 ReSaver++ (Apache-2.0, tool only), 111568 FreezeLogger (nwn9; diagnostics, AE240 gets generic part only), 111452 Vitals plugin doctor (GPL-3), 111002 Refresh Switch (restores refresh rate on exit; permissions unread), Faster USVFS (MO2 side, not a game fix), 110922 BA2 Archive Index Fix (reference lead; Addictol has Archive Limits, overlap check needed), evodube fo4lipsync (no licence: inspiration only, high-FPS lip-sync timers), fo4video (GPL-3, reference).

## F. Workshop power grid (two separate leads)

111704 Power Grid Doctor (SSGSSVegetto): modify/AI/forks allowed with credit, no DP with its assets. eblettry/PowerGridDoctor (GitHub): GPL-3.0. Both are scanners/repairers of dead grid refs; WPCLI is the better home unless KC wants it in Coyote. Ask KC.

## G. Out of scope (KC decision 2026-11-01: DLL + INI only)

All asset-only Necessity/CCCCC entries (meshes, textures, sounds, animations), every fix that adds new forms (Drink Up, Fat Man Radiation Hazard, Fixed Plasma And Pulse Explosives, MapMarkerFixes, Midnight Cult Fix, No Fast Travel From Red Death Island, Vault-88 Sandbox Fix), script replacements (No More Power Armor Battery Pathing), 111690 Interior Flashlight Brightness (tweak, restricted), 111543 Tarps Block Rain (ships 27 NIFs), 111573/111526 M.O.P (Papyrus + GE resource), 63914 LIF (bars AI-assisted derivatives), 48770 jet script (no permission), 108653 moon motion (restricted DLL), 107705 terrain smoothing (not a bug fix). Addictol-covered: Buffout 4, Baka ScrapHeap, Long Save Bug Fix, Armor Penetration, Crafting Menu Stuttering, NPC Health Overflow. Already-installed separate DLLs (Stuck LOD, Dialogue Freeze, Creation Engine Tweaks, Aspect Ratio, Sprint Stuttering, VATS Freeze): Coyote must detect and skip, not replace, unless KC says so.

## Open questions for KC

1. Build any of section B before the first tester round, or ship the tester build with section A only?
2. Power Grid Doctor: Coyote or WPCLI?
3. GPL-3 sources (PowerGridDoctor, Vitals, fo4video): allowed in a DP mod if we publish our source?
