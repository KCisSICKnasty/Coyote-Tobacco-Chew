# MediumMasters Staging Notes (Coyote Tobacco Chew)

- **Branch**: `feat/medium-masters` (do **not** merge to `main` or push until Jaymach confirms `GPL-3.0-or-later` / attribution for `LICENSE_LEDGER.csv`).
- **Source provenance**: Standalone C++17 (`MediumMasters.cpp`, F4SE `0.6.23` minimal ABI, 23 byte-verified OG `1.10.163` patch sites + 4 helper/global VAs: `0x1458cf080`, `0x140152c90`, `0x140153690`, `0x140133390`). Zero decompiled code pasted.

## Fixes Applied While Staging
1. **`MediumMasters - Set Medium Flag.pas`**: Added `if Signature(rec) = 'TES4' then continue;` in `CheckFile` so `RecordByIndex(f, 0)` (`objectID = 0`) does not falsely reject a plugin.
2. **`MediumMasters.cpp`**: Changed `Table()->count != 0` to `(Table()->count != 0 || s_haveSaveMediumNames)` in `Hook_F4SEResolveFormId` and `Hook_F4SEResolveHandle`, so removing all medium plugins from an existing save still resolves `FD` IDs to `false` instead of falling through to F4SE.

## ESLTerrainFix.dll (Not Bundled — Binary Only)
- Verified metadata: `ESLTerrainFix.dll`, `40,448 B`, SHA-256 `B4A341171FD678A657D8AF60CDA691F31D5F1CCC544DDFC493ED590DE950AD67`.
- Identity: `ESL Terrain Fix 1.0.0`, OG `1.10.163` only, single byte-verified group-label check patch, logs to `My Games\Fallout4\F4SE\ESLTerrainFix.log`.
- Needed from Jaymach: source code + `GPL-3.0-or-later` sign-off to port cleanly across OG / NG / AE.

## Known Issues & Limits (OG 1.10.163)
- **Open crash (`lexinight [aSW]`)**: `Vault13Chronicles.esp` / `Vault13Chronicles_AR2_Patch.esp` with Hope companion (`EXCEPTION_ACCESS_VIOLATION` at `Fallout4.exe+03BAB46`, `TESObjectCELL::BuildTeleportDoorList` — not in `kSites`).
- **Third-party DLL configs**: BOS, SPID, RobCo Patcher, Daytripper still compute `FE00yyyy` for `Plugin|ID` entries targeting medium plugins.
- **Tooling counts**: Vortex ignores medium masters in plugin counts; `cmtools` counts them as full.
- **Not save-safe on conversion (`lexinight`)**: `BaselinePlotsRaiders.esp`, `Domenicus Brick Colonial SS2 Addon.esp`, `GavM_SS2Addon_Interiors.esp`, `SS2_STRA_Support_Buildings.esp`, `SS2_STRA_Buildings_and_Skins.esp`, `BaselinePlotsBrotherhood.esp`.
- **Save-safe (base aSW)**: `SS2_Addon_FHE.esp`, `SS2_SIMPDDDD.esp`.
- **Next step for NG/AE**: Map all 23 patch sites + 4 helper VAs to Address Library IDs, keeping byte verification per runtime.
