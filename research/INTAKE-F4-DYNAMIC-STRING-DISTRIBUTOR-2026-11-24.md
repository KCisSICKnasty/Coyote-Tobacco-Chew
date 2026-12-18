# Intake - F4 Dynamic String Distributor (research/reference lead)

- **Date:** 2026-11-24
- **Source:** https://github.com/johnex2x/F4-Dynamic-String-Distributor
- **Author:** johnex2x
- **License:** GPL-3.0 (repo LICENSE). README also notes CommonLibF4 (MIT) and some OG 1.10.163 hooks adapted from FallHook (GPL-3.0). Upstream concept credit: SSE Dynamic String Distributor by SkyHorizon.
- **Status:** Research/reference lead only. No source downloaded into Coyote source-mods this pass; no code integrated.

## What it is

F4SE plugin that replaces game text at runtime from JSON translation files without editing plugin files. Fallout 4 port of SSE Dynamic String Distributor.

- **Runtimes:** Fallout 4 OG 1.10.163 and AE 1.11.x (one DLL, runtime-detected), with F4SE build for that runtime and Address Library for F4SE Plugins. README states NG 1.10.980/984 not supported.
- **Translation files:** `Data/F4SE/Plugins/DynamicStringDistributor/<Plugin>/*.json` (SSE-DSD-compatible format).
- **Settings:** `Data/F4SE/Plugins/DynamicStringDistributor.ini`.
- **Optional sub-plugin:** `MenuRefCountFix.dll` patches exact known AE Scaleform AddRef race in specific builds (Upscaling 1.1.1, Addictol) only when bytes match; separate optional F4SE plugin.
- **Notes from README:** JSON `conditions` read but not evaluated yet; Fallout 4 additions `rule` (INNR WNAM) and `choice` (PERK EPF2); INNR WNAM entries need `original`.

## Coyote fit / guardrails

- **Scope fit:** Low/indirect for current Coyote scope. Coyote is focused on engine-level bug fixes and guarded in-memory record fixes with independent INI switches; this is a runtime text/string replacement/localization framework, not a vanilla bug-fix candidate in the same lane.
- **License constraint:** GPL-3.0 is strong copyleft. Direct code merge into Coyote would require distributing the combined work under GPL-compatible terms and careful attribution/compliance; this is incompatible with casual code lift and should be treated as **reference-only unless KC explicitly chooses a GPL-compliant direction**.
- **Dependency/runtime:** Requires F4SE + Address Library for F4SE Plugins; NG not supported per README. Coyote's current direction uses Runtime Database (Nexus 108394) and has its own guardrails around requirements/compatibility.
- **Overlap/risk:** No obvious overlap with current Coyote modules (`InWaterPickup`, `LaserMusketNeverEnding`, 15 RecordFixes groups). MenuRefCountFix mentions Addictol as one exact-build target for a separate Scaleform race fix - if ever examined, confirm exact build matching and avoid broad patching.

## Recommendation

Keep as **research/reference lead**. Do not download/integrate code without explicit KC direction and a license-compliance decision. Revisit only if Coyote or another Suite project needs runtime string-distribution behavior and GPL-3.0 obligations are acceptable.