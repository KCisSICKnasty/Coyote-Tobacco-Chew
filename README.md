# Coyote Tobacco Chew

Native Fallout 4 F4SE plugin (`coyotetobaccochew.dll`) providing independent engine fixes and permitted native ports of existing ESP/Papyrus fixes, designed to complement Addictol.

Author: `kcissicknasty` (`KCisSICKnasty`)

## Current Checkpoint (2026-12-01)

- Target output: `F4SE/Plugins/coyotetobaccochew.dll` (with `coyotetobaccochew.ini` alongside it)
- Verified build: `native/build/ae240-development/coyotetobaccochew.dll` (33,792 bytes, SHA-256 `8BA077579A13CE645BBF9A0F315ED9D7057BF949D25181CA492184E79A7F0ACD`, reproducible)
- Packaged test archive (outside repo): `Coyote Tobacco Chew 1.0.0.zip` (SHA-256 `2C8524D0DC02DF54BECD5CD89ECAD160AB31C485512CB6158A33614124F81737`)
- Runtime validation status: **synthetic tests only** (not yet loaded in game)

## Runtime Coverage Matrix

| Runtime | Included Modules |
| --- | --- |
| AE `1.11.240` / AE `1.11.221` | `InWaterPickup`, `LaserMusketNeverEnding`, `QuestMarkerLimitFix`, `RecordFixes` |
| NG `1.10.984` | `InWaterPickup`, `LaserMusketNeverEnding`, `QuestMarkerLimitFix` |
| OG `1.10.163` | `InWaterPickup` only |

All switches default to `0` (off) in `coyotetobaccochew.ini` until validated in game. The log resets each launch with a banner naming the detected runtime and reports enabled, disabled, already-fixed, and incompatible outcomes.

## Synthetic Verification

- 12,240 water signature mutations + 16 water mock scenarios
- 369 quest-marker mutations + 14 quest-marker mock scenarios
- 17 laser mock scenarios, 8 runtime site-table cases, 42 record-engine cases, 11 batch-3 cases
- PE audit, FOMOD Validator, Vortex XML validation, and SEQ audit

## Repository Layout

- `native/` — C++/LLVM F4SE plugin source and build scripts
- `scripts/` — build and packaging utilities
- `tests/` — synthetic test suites
- `research/` — runtime offset notes, OG/NG port notes, and candidate feature register
- `artwork/` — mod artwork and thumbnails
- `PROJECT.md` — full scope, design rules, and checkpoint history
- `ASSET-SOURCES.md` & `LICENSE_LEDGER.csv` — asset provenance and license tracking
- `ECOSYSTEM.md` — cross-links to related `KCisSICKnasty` repos and forks

Third-party archives, `source-mods/`, `build/` outputs, and binary packages are excluded from Git via `.gitignore`.

## Credits & References

- Credits: `psydel`, F4SE Team, `Nukem9`
- References: Addictol (`Dear-Modding-FO4/Addictol`, Nexus #84214), Necessity (Nexus #97677)

## CI & License

- Automated Python/JSON syntax checks run via `.github/workflows/ci.yml`.
- Licensed under the [MIT License](LICENSE). Third-party adaptations remain subject to their respective credits and terms listed in `ASSET-SOURCES.md` and `LICENSE_LEDGER.csv`.
