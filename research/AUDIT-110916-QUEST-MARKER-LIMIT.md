# Audit - Nexus 110916 Quest Marker Limit Fix F4SE (v0.6, local compiled DLL)

## Status

**Static disassembly audit completed on local MIT-licensed binary. Source archive still not present.** Integration verdict: **Needs Game Binary Verification** (patch mechanism is clear and simple; RVAs/signatures should be verified against clean OG/NG/AE game binaries before Coyote port).

## Guardrails observed

- No modification to `native/build/ae240-development/coyotetobaccochew.dll` (verified unchanged post-audit: 28,160 bytes, SHA256 `e2d45a35362cbb06f15bf55a256514dc5441d38b87773279146d39ba9bb6bd36`).
- No modification to `FO4QuestMarkerLimitFix.dll`. No new binaries compiled. No unrelated dirty files in `D:\Claude` touched. No external downloads.
- Read-only inspection only using pinned LLVM tools and Python.

## Provenance / inspected artifact

| Path | Type | Size (bytes) | SHA256 |
|---|---:|---:|---|
| `D:\Claude\coyote tobacco chew\Quest Marker Limit Fix F4SE 110916 0.6 2026-11-10T09-28Z 86DAb31Z8\LICENSE` | file | 1069 | `b91c628d194aa75c19ba1f49125d83689a26e02b9fa58d703e362d55a0e6765d` |
| `D:\Claude\coyote tobacco chew\Quest Marker Limit Fix F4SE 110916 0.6 2026-11-10T09-28Z 86DAb31Z8\F4SE\Plugins\FO4QuestMarkerLimitFix.dll` | file | 142848 | `aef10fce534df69bfc07d9d41105d95c34a7d1175012266d0dfa7ae7fa2ab67f` |

**MIT License** verified present (`Copyright (c) 2026 StEdmundCool`). Preserve copyright/license notice in any derived port/attribution.

## Tooling used

- Pinned LLVM: `F:\Claude\Sources\Tools\D root intake 2026-10-23\F4SE-Vibe\BethesdaGhidraScripts-git\tools\llvm\bin`
  - `llvm-readobj.exe --file-headers --sections --exports` (imports flag unsupported in this build; imports obtained via `llvm-objdump -p`)
  - `llvm-objdump.exe -p -d -s -j .rdata`
- Python 3.15.2 (`py -3`) for string/pattern scans and byte-table extraction.

## PE / F4SE surface

- PE32+ DLL, x64, image base `0x180000000`, timestamp `2084-10-14 02:10:59` (suspicious/future timestamp; not used as evidence of behavior).
- Exports: `F4SEPlugin_Load` (0x1420), `F4SEPlugin_Query` (0x16c0), `F4SEPlugin_Version` (0x16400).
- Imports include `KERNEL32.dll`: `VirtualQuery`, `VirtualProtect`, `FlushInstructionCache`, `GetCurrentProcess`, `GetModuleHandleW`, `AcquireSRWLockExclusive`, `ReleaseSRWLockExclusive`, etc. No Address Library DLL import; no F4SE Address Library dependency visible in imports.
- Strings confirm purpose/author: `FO4QuestMarkerLimitFix`, `StEdmundCool`, `OG`, `NG`, `AE`, `F4SEPlugin_Load/Query/Version`, and detailed guard/rollback log messages.

## Patch mechanism (from disassembly)

### High-level behavior

`F4SEPlugin_Load` selects a runtime profile from a 3-entry table at `.rdata 0x180016340` (stride `0x40`, 3 entries) by comparing F4SE runtime version (`rcx+4`) against profile `+0x00`. If found, it obtains main module base (`GetModuleHandleW(NULL)`), takes a lock, checks a one-time state flag, and calls patch function `sub_180001000(moduleBase, profileEntry)`. State is recorded to avoid double-patching.

### Profile table (file/VA observed)

Base: VA `0x180016340`, file offset `0x1640` in `.rdata` (PE file offset mapping confirmed by section dump; RVA 0x16340). Three 0x40-byte entries:

| Profile | Name ptr | Version (+0x00) | Field +0x04 | Field +0x10 (8 bytes) | Record 0 RVA (+0x14) | Record 0 pattern (+0x18, 16B) | Record 1 RVA (+0x28) | Record 1 pattern (+0x2C, 16B) |
|---|---|---:|---:|---|---:|---|---:|---|
| OG | `0x18001685c` "OG" | `0x010A0A30` | `0x00060170` | `fa 40 dc 5d 94 c0 a3 00` | `0x0097C094`? wait - see byte note | `83 7D 30 30 0F 83 A0 00 00 00 48 8D 94 24 90 00` | `0x00A3C1A9` | `83 7D 30 10 73 79 49 8B 0F E8 E9 A8 B9 FF 84 C0` |
| NG | `0x180016860` "NG" | `0x010A3D80` | `0x00070020` | `C3 E5 32 66 B3 CC 97 00` | `0x0097CCB3` | `83 79 30 30 0F 83 84 01 00 00 49 8D 4B 08 49 89` | `0x0097CE89` | `83 7F 30 10 73 3D 49 8B 0E E8 79 A2 C9 FF 84 C0` |
| AE | `0x180016864` "AE" | `0x00000001` (observed; unusual) | `0x00000006` | `CC 7F 72 6A 63 07 9D 00` | `0x009D0763` | `83 79 30 30 0F 83 84 01 00 00 49 8D 4B 08 49 89` | `0x009D0939` | `83 7F 30 10 73 3D 49 8B 0E E8 99 A4 C9 FF 84 C0` |

**Byte-note correction (OG record 0 RVA):** OG profile bytes at +0x14 are `94 C0 A3 00` => RVA `0x00A3C094`, not `0x0097C094`. (The table above had a transcription typo; use `0x00A3C094`.)

### Corrected record table

| Profile | Runtime ID | Record | RVA | 16-byte expected pattern (index 3 is cap) | Original cap | Patched cap |
|---|---:|---:|---:|---|---:|---:|
| OG | `0x010A0A30` (OG 1.10.163.0) | 0 | `0x00A3C094` | `83 7D 30 30 0F 83 A0 00 00 00 48 8D 94 24 90 00` | `0x30` (48) | `0x7F` (127) |
| OG | `0x010A0A30` | 1 | `0x00A3C1A9` | `83 7D 30 10 73 79 49 8B 0F E8 E9 A8 B9 FF 84 C0` | `0x10` (16) | `0x7F` (127) |
| NG | `0x010A3D80` (NG 1.10.984.0) | 0 | `0x0097CCB3` | `83 79 30 30 0F 83 84 01 00 00 49 8D 4B 08 49 89` | `0x30` (48) | `0x7F` (127) |
| NG | `0x010A3D80` | 1 | `0x0097CE89` | `83 7F 30 10 73 3D 49 8B 0E E8 79 A2 C9 FF 84 C0` | `0x10` (16) | `0x7F` (127) |
| AE | `0x00000001` (observed in table; README claims AE 1.11.x) | 0 | `0x009D0763` | `83 79 30 30 0F 83 84 01 00 00 49 8D 4B 08 49 89` | `0x30` (48) | `0x7F` (127) |
| AE | `0x00000001` | 1 | `0x009D0939` | `83 7F 30 10 73 3D 49 8B 0E E8 99 A4 C9 FF 84 C0` | `0x10` (16) | `0x7F` (127) |

### Patch logic details

- **Record layout:** stride `0x14` bytes in profile, 2 records per profile, starting at `profile+0x14`: `u32 rva; u8 pattern[16]`.
- **Verification:** checks 16 bytes at `moduleBase + rva`. For index 3 it compares against `pattern[3]` (the cap); for other indices it compares against `pattern[i]`. Both records must match before any write.
- **Memory safety checks:** `VirtualQuery` confirms target page is MEM_COMMIT, MEM_IMAGE, allocation base == module base, range within region, protection `PAGE_EXECUTE_READ (0x20)`. `VirtualProtect` to `PAGE_EXECUTE_READWRITE (0x40)`; checks old protection is still `0x20`.
- **Write:** `lock cmpxchgb $0x7F, 0x3(%rcx,%rbp)` - atomic compare-exchange byte at `rva+3`, expecting original cap byte (`pattern[3]`). Only patches byte 3.
- **Post-verify:** rechecks all 16 bytes for both records expecting `0x7F` at index 3; on mismatch rolls back. Calls `GetCurrentProcess` + `FlushInstructionCache`.
- **Protection restore:** restores observed old protection; logs CRITICAL if restore fails.
- **Rollback:** on verification/flush failure, attempts to revert writes and restore protection; logs CRITICAL if incomplete/unverified.
- **No Address Library:** no imports/calls indicating Address Library lookup. Uses hardcoded per-runtime RVAs + 16-byte signature verification.

## Coyote / f4rd-runtime.bin feasibility mapping

### Feasibility summary

**Technically feasible as a Coyote engine module in the existing hardcoded-RVA + signature-verified style.** Not a natural "standard RD entry" in the same sense as Coyote's current `f4rd-runtime.bin` symbol lookups (GetFormByNumericID, DataHandler, etc.) because:

- Coyote currently **reads** `f4rd-runtime.bin` (Runtime Database, Nexus 108394) via `native/minimal/rdb.h`/`native/tools/rdb.py`; it does not author/ship that database.
- The two quest-marker patch sites are code-patch RVAs with per-runtime signatures, similar to `InWaterPickup` and `LaserMusketNeverEnding` (hardcoded RVA/signature, runtime-gated). They could be implemented as a new Coyote fix module with independent INI switch and OG/NG/AE/AE221/AE240 profile selection.
- If upstream Runtime Database later exposes these patch RVAs as named symbols, Coyote could resolve them through RD; until then, hardcoded verified RVAs are the direct path.
- **f4rd-runtime.bin check (2026-11-24):** Scanned local D:\\SICKnasty Suite\\mods\\Runtime Database\\F4SE\\Plugins\\f4rd-runtime.bin (264,506,801 bytes) for raw LE u32 occurrences of the 6 extracted RVAs; all counts 0. As expected, RD stores ID->RVA symbol mappings, not arbitrary patch RVAs; no existing RD symbol entry is implied. A Coyote port would need either hardcoded verified RVAs or new upstream RD keys.

### Fit against Coyote guardrails

- **Scope:** Engine-level fix (HUD quest marker caps 16/48 -> 127), fits Coyote DLL+INI-only scope. No ESP/BA2.
- **License:** MIT, `Copyright (c) 2026 StEdmundCool` - compatible with attribution-preserving port. Keep MIT notice/attribution in Coyote docs/credits.
- **Dependencies:** No new runtime dependency beyond F4SE/KERNEL32; Coyote already requires RD for record fixes but engine patches can be runtime-gated by version/signature as today. NG 1.10.984 profile exists in 110916; Coyote currently has NG/OG handling in RD/record paths and version-gated engine patches - port should follow Coyote's existing runtime policy.
- **Addictol overlap:** No known overlap from supplied Addictol v1.8.0 summary. 110916 patches HUD marker caps; Addictol's listed components do not include this fix. Still confirm before release.
- **Safety:** 110916's checks are good (signature verify, VirtualQuery, VirtualProtect old-protect check, atomic cmpxchg, post-verify, FlushInstructionCache, rollback). Coyote port should preserve equivalent or stronger guards.

### Structural safety / unknowns

- **Array/container bounds:** Raising limits to 127 assumes the game structures backing quest markers can safely hold 127 entries. The 110916 author notes limited testing with heavy third-party HUD overhauls. This is the main risk; static disassembly of the patch DLL does not prove game-side container capacity. Needs game-binary reverse engineering or careful in-game validation.
- **AE version field anomaly:** AE profile version is `0x00000001` in table, not an obvious F4SE AE version constant. Need to confirm how 110916 targets AE 1.11.x in practice (possibly "any AE"/fallback). Coyote should not copy this blindly; use explicit Coyote runtime gating.
- **NG/OG/AE RVA verification:** RVAs/signatures extracted from DLL look plausible and self-consistent but were not verified against clean game executables in this pass.
- **HUD mod compatibility:** Possible conflicts with HUD/SWF mods that assume 16/48 caps.

## Local Fallout4.exe verification (2026-11-24, read-only)

**Binaries (local, not modified):**

| Version | Path | Size | SHA256 |
|---|---|---:|---|
| OG 1.10.163.0 | `D:\SICKnasty Suite\...\1_10_163_0\Backup\Fallout4.exe` | 65,503,104 | `55f57947db9e05575122fae1088f0b0247442f11e566b56036caa0ac93329c36` |
| NG 1.10.984.0 | `D:\SICKnasty Suite\...\1_10_984_0\Backup\Fallout4.exe` | 52,552,472 | `bcb8f9fe660ef4c33712b873fdc24e5ecbd6a77e629d6419f803c2c09c63eaf2` |
| AE 1.11.191.0 | `D:\SICKnasty Suite\...\1_11_191_0\Backup\Fallout4.exe` | 55,290,280 | `81694b37816c8045855905a52c5fb13583c5803121fabb5024760892014e9bc6` |
| AE 1.11.221.0 | `D:\SICKnasty Suite\...\1_11_221_0\Backup\Fallout4.exe` | 55,293,864 | `428f9996cc4248e26c0f62f9fdd3eaf0e5eb305834b67ee5996538e593218b61` |
| AE 1.11.240.0 | `D:\SICKnasty Suite\...\1_11_240_0\Backup\Fallout4.exe` | 55,343,016 | `fdcef37ac1230af6d0b0050eb2142b139ef3a867b37b9211fb6edfcc646072f8` |

**RVA/signature verification (pinned llvm-readobj/objdump + Python, .text scan):**

| Profile pattern | Target exe | RVA | Expected | Match | Unique in .text | Byte +3 |
|---|---|---:|---|:---:|:---:|---:|
| AE rec0 `83 79 30 30 ...` | AE 1.11.240 | 0x009D0763 | as extracted | **YES** | 1 (`0x9d0763`) | 0x30 |
| AE rec1 `83 7f 30 10 ... e8 99 a4 c9 ff ...` | AE 1.11.240 | 0x009D0939 | as extracted | **YES** | 1 (`0x9d0939`) | 0x10 |
| AE rec0 same as 240 | AE 1.11.221 | 0x009D0453 | 240 pattern | **YES** | 1 (`0x9d0453`) | 0x30 |
| AE rec1 221 rel32 | AE 1.11.221 | 0x009D0629 | `... e8 89 a4 c9 ff ...` | **YES** | 1 (`0x9d0629`) | 0x10 |
| AE rec0/rec1 | AE 1.11.191 | 0x9D0453/0x9D0629 | 240 patterns | **NO** | rec0/rec1 not found at 240 RVAs | n/a |
| OG extracted patterns | OG 1.10.163 | 0xA3C094/0xA3C1A9 | extracted | **NO** | not found in .text | n/a |
| NG extracted patterns | NG 1.10.984 | 0x97CCB3/0x97CE89 | extracted | **NO** | not found in .text | n/a |

**Findings:**
- AE 1.11.240: both sites verified exactly, unique in `.text`. Patch is byte+3 only (`0x30/0x10 -> 0x7F`).
- AE 1.11.221: same instruction patterns exist at shifted RVAs; rec1 has different rel32 call target (build difference). Unique. AE 1.11.191: 240 patterns/RVAs do not match - needs separate signature/RVA verification.
- OG 1.10.163 and NG 1.10.984: **the 16-byte patterns/RVAs extracted from the 110916 DLL did not match the local clean exes**. The earlier audit's OG/NG profile mapping from the DLL is therefore **not verified** against these local binaries; do not port OG/NG RVAs without fresh verification.
- AE version-gating anomaly: 110916 AE profile version field observed as `0x00000001` in DLL table (not a normal F4SE AE runtime version). Meaning unconfirmed by this static check; Coyote must use explicit runtime gating.

**Bounds-safety disassembly (AE 1.11.240, read-only static assessment):**
- **Site 1 (0x9D0763, cap 48, `0x30(%rcx)`):** Function prologue at ~0x1409d0720 (AE240). Guard: `cmpl $0x30, 0x30(%rcx); jae return`. Insert path: if current block full (`0x20(%rbp) == 0x10(%rbp)+0xA80`), takes free block from `0x18(%rbp)` or allocates `0xA88` bytes (`call 14165b8d0`), links it, sets `0x20/0x10`. Then `incl 0x30(%rbp)`, `0x20 = r8+0x38`, copies 0x38-byte entry. Block size 0xA80 / entry 0x38 = 48 entries/block; structure has block-chaining/free-list fields (`0x08/0x10/0x18/0x20/0x28`, count at `0x30`). **Static evidence supports multi-block chaining**; raising cap to 127 would require 3 blocks and appears plausible, but is **not proven safe** without confirming all consumers/iterators respect `count` and block boundaries (and no other 48-assumption exists).
- **Site 2 (0x9D0939, cap 16, `0x30(%rdi)`):** Guard: `cmpl $0x10, 0x30(%rdi); jae skip`. Iterates separate array supplied in arg; when count>=16 skips processing loop and returns 1. Raising to 127 likely lower overflow risk than site 1, but still **not proven** (depends on downstream HUD/marker consumers).
- **Verdict impact:** AE240/AE221 signatures verified unique; OG/NG/AE191 not verified against local clean exes. Keep **Needs Game Binary Verification + structural safety proof** before Coyote port. Default off if ported.

## Integration verdict


**Needs Game Binary Verification** before Coyote port.

- The patch is small, auditable, MIT-licensed, and Coyote-scope-compatible.
- Before implementation: verify the 6 RVA+pattern records against clean OG 1.10.163, NG 1.10.984, AE 1.11.191/1.11.240 (or the exact supported AE versions) binaries; confirm AE version gating behavior; confirm game-side array/container bounds for 127 markers; add independent INI switch defaulting off until validated.

## Files not found / blocked

- Requested `0.6 BETA SOURCE` archive/folder not found in `D:\Claude\coyote tobacco chew\source-mods\` or `F:\Claude\Sources\`. This audit used the compiled local MIT-licensed DLL only. Source availability would make verification easier but is not required by the MIT license for a clean reimplementation/port with attribution.