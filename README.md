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

## 254 Full-Plugin Limit Goal & Progress

A core investigation goal for Coyote Tobacco Chew was determining whether a DLL could bypass Fallout 4's **254 full-plugin ceiling** or introduce an `0xFD` medium plugin tier. Full static analysis is documented in `research/FULL-PLUGIN-LIMIT-VERDICT-2026-12-12.md` (AE `1.11.240`).

### Engine Verdict
- **Cannot be raised by a DLL.** The 32-bit FormID space is fully allocated: `0x00`–`0xFD` full (254 × 2²⁴), `0xFE` light (4,096 × 4,096), and `0xFF` dynamic (`254 × 2²⁴ + 4,096 × 4,096 = 2³²` exactly; `0xFD` is already the 254th full slot).
- `LookupFormID` (`0x2EC910`) and `AdjustID` (`0x2F91C0`) have only two branches (full vs. `0xFE` light). `AddCompileIndex` (`0x2E6DC0`) has no cap to patch and truncates via `movzx edx, al`, so plugin #255 silently aliases `0xFE`.
- AE `1.11.240` `.text` census counted 268 `shr reg,0x18`, 38 `cmp r/m32,0xFE`, 411 `and r/m32,0xFFF`, and 16 `cmp r/m32,0xFD` instructions (plus F4SE serialization, third-party DLLs, and save format).
- Verified xFOEdit `4.1.5s` `-PseudoMedium` is inert (only `-PseudoESL` is implemented as a CLI switch); medium plugin support is editor-core / Starfield-only (`gmSF1`).

### Progress & Current State
1. **Load-order audit (`research/LOADORDER-AUDIT-2026-12-12.txt`)**: read-only measurement of a 2,601-plugin `SICKnasty Suite` profile (`Default`) found 2,300 light, 301 full (47 over ceiling) — 23 eligible for light promotion, 133 fixable via compaction (local FormIDs above `0xFFF`), and 145 permanently ineligible (85 add `CELL`, 42 masters, 9 >4,094 new records, 9 short of spare local IDs).
2. **Runtime `LightPromotion` prototype built & tested (2026-12-12)**: hooked the 5 verified `AddCompileIndex` call sites (`0x2E8196`, `0x2E81D8`, `0x2EDDF4`, `0x2F764A`, `0x2F76FF`) on AE `1.11.240` to set flag `0x200` on qualifying plugins before index assignment. Scanned 185 Steam Data plugins with 0 desyncs and passed 11 unit cases in `native/tests/test_lightplan.py` (never run in game).
3. **Removed at author direction (2026-12-12c)**: Coyote Tobacco Chew does **not** ESL-ify plugins at runtime. `LightPromotion` was deleted and the DLL rebuilt byte-identically to the 33,792-byte baseline (`8BA07757...`).
4. **Analysis tools retained (not compiled, not shipped)**: `tools/lightplan.py`, `tools/CoyotePluginReport.ps1`, `tools/loadorder_audit.py`, and `native/tests/test_lightplan.py` remain available for read-only classification. Overflow resolution lives outside Coyote (merging via `MERGEnasty`, offline compaction/ESL-flagging, or trimming).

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
