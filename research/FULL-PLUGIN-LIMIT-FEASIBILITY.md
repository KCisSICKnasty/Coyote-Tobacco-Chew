# Full plugin limit feasibility — AE 1.11.240.0 (read-only investigation, 2026-11-24)

**Status:** read-only research/architectural design. **No Coyote DLL/code changes.** `native/minimal/plugin.cpp` unchanged. Release DLL unchanged: `native/build/ae240-development/coyotetobaccochew.dll`, 28,160 B, SHA256 `e2d45a35362cbb06f15bf55a256514dc5441d38b87773279146d39ba9bb6bd36`.

## Scope / guardrails

- Read-only static analysis only. No memory patch, no hook, no game test/install claim.
- Clean AE240 binary only: `D:\SICKnasty Suite\plugins\data\RootBuilder\DSteamLibrarysteamappscommonFallout_4\1_11_240_0\Backup\Fallout4.exe` (not modified).
- No GPL-3.0 code copying (Addictol/CommonLibF4/SSE Engine Fixes). No new player runtime deps beyond F4SE + Runtime Database (Nexus 108394, `f4rd-runtime.bin`) + `KERNEL32`.
- OG/NG/AE191/AE221 not fully mapped here; each runtime requires separate verified machine-code support.

## Verified AE 1.11.240.0 evidence (static, llvm-objdump 20.1.8)

### TESDataHandler mod arrays / FormID lookup

`TESDataHandler::LookupFormID`-shape function at **VA `0x1402EC910`** (RVA `0x2EC910`):

- Signature (16 bytes): `48 8B C1 8B CA C1 E9 18 81 F9 FE 00 00 00 75 1D`
- Decodes `modIndex = formID >> 24`.
- If `modIndex == 0xFE` (light): `lightIndex = (formID >> 12) & 0xFFF`; bounds check `lightIndex < *(handler+0xFE8)`; returns `*( *(handler+0xFD8) + lightIndex*8 )`.
- Else full: bounds check `modIndex < *(handler+0xFD0)`; returns `*( *(handler+0xFC0) + modIndex*8 )`.
- Out of range returns null.

**Inferred layout (strong static evidence, not a published SDK guarantee):**

| Handler offset | Observed use | Confidence |
|---:|---|---|
| `+0xFC0` | full mod file pointer array | High |
| `+0xFC8` | full mod capacity/count limit passed to allocator (read by AddCompileIndex path) | Medium |
| `+0xFD0` | full mod count | High |
| `+0xFD8` | light mod file pointer array | High |
| `+0xFE0` | light mod capacity/count limit passed to allocator | Medium |
| `+0xFE8` | light mod count | High |

### AddCompileIndex / RegisterFile

`TESDataHandler` file-registration/index-allocation function at **VA `0x1402E6DC0`** (RVA `0x2E6DC0`):

- Signature: `48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 57`
- Scans full array (`+0xFC0/+0xFD0`) then light array (`+0xFD8/+0xFE8`) for existing file pointer; returns if already present.
- Calls `IsLight` at `0x1402F91A0` (`8B 81 34 03 00 00 C1 E8 09 24 01 C3 ...`, tests file flags `+0x334` bit 9 / `0x200`).
- **Light path:** allocates index via generic allocator `0x141659940` with count at `+0xFE8`, capacity from `+0xFE0`, r9d=8; stores file in `+0xFD8` array; sets compile index byte `0xFE` via `SetCompileIndex` `0x1402F74D0`; stores 16-bit light index at file `+0x372`.
- **Full path:** allocates index via `0x141659940` with count at `+0xFD0`, capacity from `+0xFC8`, r9d=8; stores file in `+0xFC0` array; sets compile index via `0x1402F74D0` using allocated byte; stores `0` at file `+0x372`.

### SetCompileIndex / AdjustID

- `SetCompileIndex` **VA `0x1402F74D0`**: `81 A1 30 03 00 00 FF FF FF 00 0F B6 C2 C1 E0 18` — masks file `+0x330` high byte, ORs compile index << 24, stores byte at file `+0x370`, updates `+0x50` via vtable when present/non-FE.
- `AdjustID` **VA `0x1402F91C0`**: `C6 42 03 00 8B 81 34 03 00 00 C1 E8 09 A8 01 74` — clears top byte; if light flag set: `FE | (lightIndex+0x372)<<12 | (id & 0xFFF)`; else sets top byte from `+0x370`.
- Plan-confirmed second inlined conversion exists around `0x2F9B00` region (not fully re-audited this pass); all inlined conversions must be inventoried before any experiment.

### Generic index allocator

- Allocator **VA `0x141659940`**: `40 53 48 83 EC 30 45 8B D0 48 8B C2 44 8B 01 48 ...` — generic growable array index allocator. If `count < capacity` returns current count and increments; else attempts grow via vtable; returns `-1` on failure. **No hardcoded 254 cap inside allocator itself; cap comes from supplied capacity/array behavior.**

### Compile/load context (partial)

- Function at **VA `0x1402E8020`** (large prologue, iterates TESDataHandler `+0xFB0` file list, calls `AddCompileIndex` at `0x2E8196`/`0x2E81D8`, calls `0x2F74C0`/`0x2EEFF0`, sets `+0xFA0=0xFF000800`, iterates full and light arrays after compile). Likely a major compile/load pass; exact symbol name not verified (objdump symbol labels in this exe are unreliable).
- 0xFD0/FE8 offset references are widespread (70/65 hits) — full admission/cap path is not reduced to one compare in this pass.

## RDB / Addictol

- `native/tools/rdb.py` loaded `D:\SICKnasty Suite\mods\Runtime Database\F4SE\Plugins\f4rd-runtime.bin` (264,506,801 B) but no `CompileFiles`/`AddMod`/`LoadMod`/`ConstructObjectList`/`GetModIndexFor` ASCII symbol strings found by simple scan; RDB may not expose these by those names. Do not assume RDB has the needed IDs without a targeted ID lookup.
- **Addictol v1.8.0** (Nexus 84214, GPLv3 w/ exceptions, coexist-only/no merge): inspected local `D:\SICKnasty Suite\mods\Addictol\f4se\plugins\Addictol.toml`. Observed settings cover heap/scaleform/facegen/IO/archive/crafting/UI/workshop/ESL checks etc.; **no plugin-slot/254 full-plugin cap lift, no FD medium namespace, no TESDataHandler mod-index expansion** observed. Overlap with 254-cap work: **none identified**. Addictol remains coexist-only; no code merge.

## Strategies

### Strategy 1 — Patch TESDataHandler admission / index allocation (conceptual)

**Idea:** raise full-mod capacity and allow indices beyond 0xFD/0xFE where safe.

**Pros:** closest to "real" slot increase; uses existing full-mod path.

**Cons / blockers:**
- **FormID encoding conflict:** full FormID uses top byte as mod index. Indices `0xFE` and `0xFF` already reserved (light/dynamic). `0xFD` is a possible medium-tier prefix only with a different local-ID layout, not a normal full slot.
- **One-byte assumptions everywhere:** F4SE `ModInfo`/serialization, Papyrus plugin APIs, save plugin tables, inline `>>24`/`==0xFE` checks in third-party DLLs, and engine code all assume byte mod index semantics.
- **Capacity is not the only gate:** array storage, lookup, save/load remap, master mapping, and every consumer must agree.
- **Risk:** catastrophic FormID collisions/misresolution if any 0xFE/0xFD/0xFF meaning is confused.

**Verdict:** not feasible as a simple cap patch. Requires full encoding/ABI/save migration design.

### Strategy 2 — Virtual plugin layer / FD medium namespace

**Idea:** reserve `FD` as medium tier: `FD | mediumIndex(8) << 16 | localID(16)`, 256 medium plugins * 65,536 local IDs. Keep 00-FC full, FE light, FF dynamic.

**Pros:** preserves existing FE/FF meanings; bounded extension; can coexist with existing full/light logic if all callsites are updated.

**Cons / blockers:**
- **Existing FD-prefix runtime keys:** plan already identified AE240 `0x4CA8C9`/`0x4CAA18` building FD-prefixed 32-bit keys passed to `0x21AD560`. Must prove these keys never collide with FormIDs or choose another prefix. This is a hard blocker before prototype.
- **All ID conversion sites:** `AddCompileIndex`, `AdjustID`, both inlined conversions, lookup, save remap, master refs, Papyrus/F4SE serialization, and every DLL with inline decoding.
- **Save compatibility:** old saves cannot understand FD medium owners; Coyote would need explicit save-version/migration and fail-safe behavior. Loading such a save without Coyote must be impossible or clearly rejected.
- **F4SE/third-party DLLs:** must not patch other DLLs silently; incompatible DLLs need explicit detection/reporting.

**Verdict:** most plausible research path, but still high-risk/architectural. No prototype until FD-prefix collision, save format, and consumer audit are resolved.

### Strategy 3 — Loader-level virtualization / plugin consolidation

**Idea:** merge/consolidate/virtualize plugins at load so physical full slots stay under cap while preserving logical identity.

**Pros:** avoids changing FormID encoding in engine/runtime.

**Cons / blockers:**
- Must preserve masters, references, GetFormFromFile/plugin queries, scripts, facegen/SEQ/voice paths, load order semantics, and save identity.
- Conflict resolution and record ownership become product behavior, not transparent infrastructure.
- Breaks user expectations around plugin identity and compatibility.

**Verdict:** useful as tooling/workflow (MERGEnasty/merge pipeline), not a transparent engine cap lift.

## Risk matrix

| Risk | Impact | Likelihood in naive patch | Mitigation |
|---|---:|---:|---|
| FormID collision/misresolution (FE/FF/FD/full byte reuse) | Critical | High | Do not reuse reserved prefixes; prove disjoint key spaces. |
| Save corruption / identity drift | Critical | High | No existing-save support; versioned save records + hard fail-safe without handler. |
| F4SE/third-party inline decode mismatch | Critical | High | Inventory DLLs; explicit compatibility mode; never silently patch foreign DLLs. |
| Inlined engine conversions missed | High | High | Whole-.text pattern sweep + manual RE for every conversion site. |
| FD runtime-key collision (`0x4CA8C9/0x4CAA18` path) | High | Medium/Unknown | Reverse `0x21AD560` key domain before any FD prototype. |
| Papyrus/GetFormFromFile/mod-index API ambiguity | High | High | Define and test API semantics; versioned compatibility layer. |
| OG/NG/AE divergence | Medium | High | Separate signatures/RVAs/tests per runtime. |

## Save-safety invariants (required before any prototype)

1. **No silent remap on existing saves.** A save using extended IDs must carry explicit version/marker data.
2. **Fail closed without support.** Loading extended-save data without the responsible handler must not reinterpret IDs as vanilla slots.
3. **Stable identity.** A logical form identity must not change across load order changes except where explicitly documented and migration-backed.
4. **No FD/full aliasing.** A medium/local ID encoding must never decode as a different full/FE/FF form.
5. **F4SE co-save round-trip.** Serialization must preserve owner identity with versioned records.
6. **No foreign-DLL patching.** Incompatible DLLs are detected and reported, not byte-patched.

## Minimal proof-of-concept recommendation (if approved later)

1. **Do not implement in current Coyote DLL yet.** Keep this as a separate approved experiment branch/build target.
2. **Phase A - evidence completion:** disassemble 0x141659940 capacity source for `+0xFC8`, all 0xFD0/FE8 writers, all `>>24/FE/FF` conversions, FD-key consumers `0x4CA8C9/0x4CAA18/0x21AD560`, save plugin table serialization, F4SE co-save format.
3. **Phase B - synthetic model:** offline allocator/ID remap simulator with collision/fail-closed tests (already partially done in prior research; extend for FD key domain).
4. **Phase C - isolated fresh-profile prototype:** only AE240, only synthetic plugins, no existing saves, explicit "experimental" INI off by default, detailed logging, no third-party DLL patching.
5. **Phase D - F4SE/DLL compatibility report:** enumerate active DLLs, classify decode behavior, block known-incompatible combinations.

## Conclusion

**Not 100% feasible as a simple patch.** AE240 evidence confirms the byte-mod-index/full-light split (`LookupFormID` 0x2EC910), AddCompileIndex allocation path (0x2E6DC0), SetCompileIndex/AdjustID (0x2F74D0/0x2F91C0), and generic allocator (0x141659940) with handler-supplied capacity. The hard problems are FormID namespace/ABI/save compatibility and exhaustive consumer updates, not only raising a count. Strategy 2 (FD medium namespace) is the least-bad architectural direction, but it remains blocked by FD runtime-key collision proof, save/co-save format design, and third-party DLL compatibility. No engine patch should be implemented until these blockers are closed and KC approves the architecture.
