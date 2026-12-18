# Full-plugin limit: engine verdict (AE 1.11.240)

Date: 2026-12-12. Static analysis of the installed `Fallout4.exe` (55,343,016 B, SHA256 FDCEF37AC1230AF6D0B0050EB2142B139EF3A867B37B9211FB6EDFCC646072F8), which is byte-identical to the preserved copy under `D:\SICKnasty Suite\...\1_11_240_0\Backup\Fallout4.exe`. No live game file was modified. Nothing here is in-game validated.

Supersedes the working assumption in `MEDIUM-PLUGIN-TIER-PLAN.md`. That plan's design is still described there; this file records why it cannot be built as a DLL patch.

## 1. The namespace is exactly full

A FormID is 32 bits and every bit is already spoken for:

| Range | Meaning | Slots | Forms per slot |
|---|---|---|---|
| `0x00`-`0xFD` | full plugin compile index (top byte) | 254 | 2^24 |
| `0xFE` | light plugin: 12-bit light index in bits 12-23, 12-bit local ID | 4096 | 4096 |
| `0xFF` | runtime-created ("dynamic") forms | n/a | 2^24 |

254 x 2^24 + 4096 x 4096 = 2^32. There is no unused byte and no unused bit. `0xFD` is not "spare": it is the 254th full slot and is already counted in the 254.

The only way to add plugin slots is therefore to re-partition local-ID space, which is exactly the medium-tier idea (one `0xFD` slot of 2^24 forms becomes 256 medium slots of 2^16 forms). That is a real, mathematically valid trade. It is also a change to FormID semantics for the entire engine, and the rest of this file shows why an external DLL cannot impose it.

## 2. What the engine actually does (AE240 RVAs)

### 2.1 `LookupFormID` - `0x2EC910`

```
cmp  ecx, 0xFE            ; top byte
jne  full
  ; light: index = (id >> 12) & 0xFFF, bound = [file+0xFE8], array [file+0xFD8]
full:
  ; array = [file+0xFC0], bound = [file+0xFD0], index = top byte
```

Decoder is a plain top-byte dispatch. `0xFD` and `0xFF` get no special case: `0xFD` would index the full array like any other full slot. There is no medium branch to enable.

### 2.2 `AddCompileIndex` - `0x2E6DC0`

1. Linear search of the full array (`+0xFC0`, count `+0xFD0`) for the `TESFile*`; return that index on hit.
2. Linear search of the light array (`+0xFD8`, count `+0xFE8`); return that index on hit.
3. On miss, call `IsLight` (`0x2F91A0`, flag bit 9 of `[file+0x334]`):
   - light: append to the light array, `SetCompileIndex(file, 0xFE)`, write light index word to `[file+0x372]`.
   - full: append to the full array, then:

```
1402e6edb  cmp  eax, -1                  ; append failed?
1402e6ee2  mov  edx, eax
1402e6ee8  movzx edx, al                 ; <-- compile index truncated to 8 bits
1402e6eee  call 0x1402F74D0              ; SetCompileIndex
1402e6ef3  mov  word [rbx+0x372], 0      ; not a light file
```

There is no count check anywhere in this function. The array is a generic growable container (`0x141659940`) and it will happily append entry #255. The limit is not enforced here - it is *inherent* in `movzx edx, al`: plugin #255 (index 254 = `0xFE`) gets `0xFE` written as a **full** compile index, i.e. straight into the light namespace, and its light-index word is written as 0. Plugin #256 becomes `0xFF`, etc.

So exceeding 254 full plugins does not produce a clean "too many plugins" error at this layer. It produces overlapping compile indices, which means form IDs that resolve to the wrong file. That is the silent-corruption path that makes the cap a hard safety limit rather than a policy setting.

### 2.3 `AdjustID` - `0x2F91C0`

```
1402f91c0  mov  byte [rdx+3], 0          ; clear top byte
1402f91c4  mov  eax, [rcx+0x334]
1402f91ca  shr  eax, 9
1402f91cd  test al, 1
1402f91cf  je   full_branch
            ; light
1402f91d4  and  r8d, 0xFFF
1402f91db  or   r8d, 0xFE000000
1402f91e5  movzx eax, word [rcx+0x372]
1402f91ec  shl  eax, 0xC
1402f91ef  or   eax, r8d                 ; FE | lightIndex<<12 | (id & 0xFFF)
full_branch:
1402f91f5  movzx eax, byte [rcx+0x370]   ; compile index byte
1402f91fc  shl  eax, 0x18
1402f91ff  or   [rdx], eax               ; id | compileIndex<<24
```

Two branches: light or full. No third branch, and the full branch never inspects the local ID. A medium encoding (`FD | mediumIndex<<16 | localID`) has to be added here *and* kept consistent everywhere else.

### 2.4 Size of "everywhere else"

Instruction census of the AE240 `.text` section:

| Pattern | Count |
|---|---|
| `shr r/m32, 0x18` | 213 |
| `shr r/m64, 0x18` | 55 |
| `cmp r/m32, 0xFE` | 38 |
| `cmp r/m32, 0xFD` | 16 |
| `and r/m32, 0xFFF` | 411 |
| `test r/m32, 0xFF000000` / `0xFF` | 8 |

`LookupFormID` and `AdjustID` are only two of the sites that make the full/light decision. Ownership tests, `GetFile`, record-header rewriting, save remapping, hashing, the console resolver and the previs/archive paths all inline their own `>> 24` and `== 0xFE` logic. A medium tier has to be correct at every one of the 268 shifts and 38 `0xFE` comparisons, or a form silently belongs to the wrong plugin.

Beyond the exe, the same decode exists in F4SE (`InternalSerialization` writes a mod index byte plus a light index, and knows only `0xFE`), in every F4SE DLL that inspects form IDs (RobCo Patcher, Base Object Swapper, SPID-style distributors, MCM, loggers), and in the save/co-save format itself.

## 3. xEdit's "medium" symbols are not FO4 support

`xSFEdit.exe` and `xFOEdit.exe` both contain `_MediumSlot`, `CreateMedium`, `MaxMediumSlot`, `MediumFullSlot`, `IsMediumSlot`, `fsPseudoMedium`, `fsMediumCompatible`, `GetMediumMaster`, `GetIsMedium`, `SetMedium`, `mfHasMediumFlag`. That is shared xEdit core code compiled into both editors, not FO4 support.

The core gates it behind an explicit per-game capability, `TwbGameDef.ComputeCapabilities` in `Core\wbInterface.pas`:

```pascal
if (aGameMode in [gmSSE, gmEnderalSE, gmFO4, gmSF1]) or aInputs.LightSupport then
  Include(Result, gcLightPlugins);
if (aGameMode in [gmSF1]) or aInputs.MediumSupport then
  Include(Result, gcMediumPlugins);
```

Light is on for FO4 by game mode; **medium is on only for Starfield** (`gmSF1`), or for another game whose own definition sets `MediumSupport`. FO4 does not. Slot kinds are then a per-game set (`TwbSlotLayout = set of TwbSlotKind`, where `TwbSlotKind = (skLight, skMedium)`), and every slot limit is read through `TwbFileID.MaxFullSlot/MaxLightSlot/MaxMediumSlot(SlotLayout)`.

Two more confirmations:

- `TES5Edit/TES5Edit@dev:wbLoadOrder.pas` and `wbImplementation.pas` contain **0** occurrences of `Medium` in the download tested; the implementation lives in the shared core files above.
- `CommonLibSF`'s `TESDataHandler.h` / `TESFile.h` define medium; `CommonLibF4` has no medium member in `TESFile.h`.

Medium slots are a Starfield format feature. The FO4 editors ship the shared-core symbols because they link the same code, not because the FO4 runtime has a hidden medium mode.

## 4. Verdict

**The 254 full-plugin limit cannot be raised by a DLL.** It is a namespace property, not a check with a bypass:

- The 32-bit FormID space is fully allocated: 254 full slots + 4096 light slots + dynamic.
- The engine decoder dispatches only on `0xFE` and otherwise treats the top byte as a full index.
- The loader has no cap to patch; it truncates the index to 8 bits and silently aliases past 254.
- An `0xFD` medium tier requires patch correctness at 268 inlined shifts plus 38 explicit `0xFE` tests in the exe alone, plus F4SE, plus every third-party DLL, plus the save format - and its failure mode is corrupted saves rather than a visible error.

The earlier conclusion that a "simple cap patch" is infeasible was right, and it extends to the FD tier: the medium partition is sound arithmetic, but it is an engine reimplementation, not a patch. I recommend against spending the 1.0.0 release on it.

## 5. What can still be shipped honestly

1. **Guard instead of corrupt (safe, small, definite value).** Coyote already sits in-process at load. It can count full/light plugins as the engine builds them and, before entry 255 would be truncated, log the exact plugin and refuse to let the engine alias compile indices. Users get a readable stop instead of form IDs pointing at the wrong file. No FormID changes, no save format changes.
2. **Slot recovery report (safe, small).** Parse the loaded plugin headers and list which plugins are ESL-eligible by the same rules xEdit uses (`<=4096` new records, all local IDs `<=0xFFF`, no new `CELL` records - the last one matters for FO4 previs/precombine). That tells the user exactly which slots they can reclaim, with the caveat named rather than hidden.
3. **Runtime light promotion (experimental, opt-in, actually gains slots).** Force flag bit 9 on qualifying `TESFile`s before `AddCompileIndex` runs, so the engine assigns a normal `0xFE` light index. Because `0xFE` is a native path, nothing else in the engine needs rewriting - unlike FD. Cost: saves made with it record light IDs and need Coyote to reload, and the admission check must be conservative (exclude new-CELL plugins). This is the only DLL-side option that increases the number of loaded plugins, and it is bounded by the 4096 light slots and by how many plugins actually qualify.
4. **Static routes stay the real answer** for plugins that do not qualify: ESL-flag them in xEdit, or merge them.

Option 1 and 2 are release-safe with no user risk. Option 3 is a genuine capacity increase and is testable in the headless harness, but it is a policy decision: it re-flags other authors' plugins in memory and makes saves Coyote-dependent.

## 6. Open items if option 3 is chosen

- Confirm where bit 9 of `[file+0x334]` is first set from the TES4 header, and whether the load-order builder decides full/light before or after that point. Hook must be strictly before the `IsLight` call inside `AddCompileIndex`.
- Verify the builder does not pre-size the light array from header flags and reject an increased light count.
- Prove the admission scan cannot mis-classify: record count, max local ID, new-CELL presence, and master resolvability.
- Re-test the `0x4CA8C9` / `0x4CAA18` FD-key risk from the old plan only if FD is ever revisited; it is moot for options 1 and 2 and for native light.
- Run in the headless harness at 300 plugins before any tester build.

## 7. Implementation status, 2026-12-12

KC chose option 3. The module exists in `native/minimal/plugin.cpp` as `LightPromotion`, AE 1.11.240.0 only, default off.

Resolutions against section 6:

- **Where the header flag is set.** Not needed. The module sets bit 9 at the `AddCompileIndex` call site itself, so it is unconditionally earlier than the `IsLight` test inside `AddCompileIndex` that picks the array. No second parser to find and no ordering race.
- **Pre-sizing of the light array.** No evidence of it. The light array is a `BSTArray` grown by the same append helper as the full array (`0x141659940`), and `LookupFormID` bounds it by its live size at `[+0xFE8]`. The module refuses to promote past 4090 to stay inside the 4096 ceiling.
- **Admission scan.** Implemented by reading the plugin file: no CELL, at most 4094 new records, every new local ID at most `0xFFF`, at most 253 masters, plus a signature walk that fails closed on any unknown record signature or truncated data. New records are identified by `formId >> 24 == masterCount`, matching the test `AdjustID` uses. Validated against all 185 plugins in the Steam `Data` folder with zero walk desyncs, and against 11 synthetic cases.
- **Master resolvability.** Only partially checked: master count is read from the file, and `TESFile` exposes `masterCount` at `+0x358` and `masterPtrs` at `+0x360`, but the module does not yet verify that every master pointer is loaded before promoting. This is the largest remaining admission gap.
- **Harness run at 300 plugins.** Not done. Nothing has been executed in memory.

The threshold is `fullCount >= 254`, using the full array's live size at `[handler+0xFD0]`. This is required rather than optional: a promoted plugin consumes no full slot, so every later plugin also sees 254 and must be promoted too, or it takes the colliding index anyway. The module therefore promotes the tail of the load order, not one entry.

Refusal is not protection. A plugin that fails admission keeps the aliased full index the engine already assigns it today, so the log line is the only difference. Only promotion changes behaviour.

## 8. What this does to the real load order, 2026-12-12

Measured on `D:\SICKnasty Suite`, profile `Default`, read-only, with `tools/loadorder_audit.py`. Every active plugin was resolved to a file, its 24-byte header read, and every full plugin walked by `tools/lightplan.py`.

| | count |
|---|---|
| active plugins | 2601 |
| already light (`0x200`) | 2300 |
| full | 301 |
| full slots | 254 |
| over the ceiling | 47 |
| promotable by the DLL today | 23 |
| still short after promotion | 24 |
| fixable by FormID compaction | 133 |
| permanently ineligible | 145 |

Promotion alone does not close this load order. It recovers 23 of the 47 missing slots; 24 would still collide.

Why the other 145 cannot ever be light plugins: 85 add new CELL records, 42 are master files, 9 have more local IDs above `0xFFF` than there are spare slots in `0x800..0xFFF`, and 9 add more than 4094 records (one adds 377,784).

The remaining 24 can come from the 133 plugins refused only because some local FormIDs sit above `0xFFF`. `F:\Claude\Tools\esl_compact.py` closes those by renumbering the out-of-range IDs into the free `0x800..0xFFF` window and rewriting every reference inside the plugin, then a dependent remap pass rewrites external references.

Verified on `TrainBar.esp` (2 masters, 261 new records, highest local ID `0xEEB3`): after compaction the highest ID is `0xFB2`, the plugin passes admission, all 484 records and 13 groups survive, all 16 compressed records decompress to identical lengths, the subrecord signature and length list is unchanged for every record, and only 79 records contain changed bytes. The only size difference in the file is the recompressed payload.

Two limits on that path, neither of them solved here:

- Compaction changes stored FormIDs, so it invalidates existing saves and every external reference to the compacted records. The dependent remap is mandatory, not optional.
- Promotion changes a plugin's runtime FormIDs, so a save that already resolves that plugin's records loses them. Both switches are new-game features. `coyotetobaccochew.ini` says so.

So the honest total answer to "raise the 254 limit": nothing raises it, promotion buys 23 slots here, compaction buys the rest at the cost of a new game and a dependent remap pass, and 145 plugins in this order can never be light whatever is done to them.

## 9. Removal, 2026-12-12b

KC rejected option 3 the same day: Coyote does not ESL-ify plugins. The module was deleted from `native/minimal/plugin.cpp`, `[LightPromotion]` was removed from the INI and the build script, and the rebuild came out byte-identical to the 2026-12-01 delivery build (33,792 B, `8BA077579A13CE645BBF9A0F315ED9D7057BF949D25181CA492184E79A7F0ACD`). Nothing in Coyote writes a plugin flag or converts a plugin now. Sections 7 and 8 above stay as the record of the exchange, not as a description of the shipped DLL.

## 10. Review of F:\Claude for an existing way to raise the limit (2026-12-12b)

KC asked for `F:\Claude\Tools`, `F:\Claude\Sources`, `F:\Claude\Script Library` and `F:\Claude\Resource Library` to be searched for anything that could make a raise possible. Result: nothing there raises it, and the closest artefact is the proof that the BA2 case does not transfer.

**Addictol, the mod whose BA2 raise started this.** `F:\Claude\Sources\Addictol_gpl3` has `AdModuleArchiveLimits.cpp` (~1,450 lines) and no plugin module of any kind; its module list in `AdRegisterModules.cpp` contains ArchiveLimits, ReferenceHandleLimitWarning, MaxStdIO and similar, none for plugins. The archive raise works because the archive system stores a small 8-bit `dataFileIndex` in a struct Addictol owns the readers/writers for, so it adds a `dataFileHighIndex` byte beside it (`namespace BSGraphics { struct Texture { ... uint8_t dataFileIndex; ... uint8_t dataFileHighIndex; ... } }`) and patches those readers. Even that is off by default on 1.11.240 because "1.11.240 reworked the archive index layout these patches hardcode". A FormID has no spare byte: the compile index is the top byte of every stored form ID, in record data, in saves and in every third-party DLL. The BA2 fix moved a private index into a private struct; the plugin limit is the public 32-bit ID namespace.

**xEdit's medium flags are editor-side, not engine support.** `xFOEdit.exe` contains `fsPseudoLight fsLightCompatible fsPseudoMedium fsMediumCompatible fsPseudoUpdate fsUpdateCompatible fsIsOfficial fsCompareToHasSameMasters` as one flag-set enum. Those are compare/merge flags. `F:\Claude\Tools\add_pseudomedium_mo2.py` records KC adding `-PseudoMedium` to the xFOEdit/FO4Edit launchers on 2026-12-01; it makes the editor model medium slots, and it cannot make the game decode them. The per-game capability gate from section 3 still applies.

**Every ESL tool in the tree converts plugins; none expands the namespace.** `F:\Claude\Tools`: `esl_compact.py`, `esl_renumber_low.py`, `esl_remap_dependent.py`, `add_pseudomedium_mo2.py`, `Exo-ESLifier_uv2.7z`; `F:\Claude\Sources\KC's Plugins Dubbed ESL FOMOD`. These are the static route named in section 5 item 4, and they all end in a `0x200` flag or a merged record set, i.e. the thing KC just ruled out for Coyote.

**Nothing in the libraries implements full-slot expansion.** `F:\Claude\Resource Library` and `F:\Claude\Script Library` were queried for the limiter terms; the only hits are the tools above, the Coyote audit scripts, and Addictol. `commonlibf4` variants in `F:\Claude\Sources` (Luca, Ryan, shad0w, VR, DCCStudios) have no medium member in `TESFile`, matching section 3.

## 11. The xEdit copy: what its "medium" support really is (2026-12-12b)

Checked on KC's own copy, `F:\Claude\Tools\xEdit (F root copy 2026-12-02)`, `xFOEdit.exe` 4.1.5s x64 build `1D591306` (45,112,832 B).

**The `-PseudoMedium` argument KC added on 2026-12-01 does nothing.** The only `-Pseudo*` switch string in the binary is `-PseudoESL`, whose help text is: "*xEdit will check if the module falls within ESL constraints (not containing new records with ObjectIDs > $FFF) and load the file like an ESL (mapped into the FE xxx namespace) if possible*". A full scan of the exe for `-Pseudo[A-Za-z]*` returns exactly one occurrence. xEdit tests for a switch by looking for its literal `-Name` in the command line, so if no code contains `-PseudoMedium`, the argument is never read. `F:\Claude\Tools\add_pseudomedium_mo2.py` (which rewrote the two MO2 launcher entries to `-FO4 -PseudoESL -PseudoMedium -IKnowWhatImDoing`) is therefore inert: harmless, but it buys nothing and can be removed without changing anything.

**A medium tier does exist in xEdit's own core.** Strings present in the exe:

- game constant `gcMediumPlugins`, plus `gcNextMediumSlot`, `MediumSupport`, `IsMediumSupported`
- slot model: `_MediumSlot`, `MaxMediumSlot`, `MediumFullSlot`, `IsMediumSlot`, `AllocateMediumSlot`, `SetMedium`, `GetIsMedium`, `GetIsMediumDirect`, `GetMediumMaster`, `GetMediumMasterCount`
- menu items: `mniNavCompactFormIDsMedium`, `mniNavCompactFormIDsMediumP`
- per-file editor settings in the same field-settings set as the light ones: `fsPseudoLight fsLightCompatible fsPseudoMedium fsMediumCompatible fsPseudoUpdate fsUpdateCompatible fsIsOfficial fsCompareToHasSameMasters`, with `IgnoreMedium`/`PseudoMedium` checks

So xEdit can *model* a medium namespace: it can mark a file as pseudo-medium, count it as medium-compatible, allocate medium slots, compact FormIDs into medium space and resolve medium masters. That is a load-order model inside the editor, gated by a per-game constant (`gc*`), and it is not exposed to scripts - `F:\Claude\Sources\xEditScripts_gpl3\Scripts` and `xeditlib_mit\xelib.js` have zero hits for medium, so no Pascal script or xelib caller can use it.

**It does not give FO4 engine support.** The shipped `Fallout4.exe` has two dispatch branches and no third (sections 2.1-2.3), so a medium-encoded FormID would index the full array at `0xFD` like any other full slot and resolve to the wrong file. Editor modelling cannot change that, and a medium file authored by xEdit would be loaded by the game as an ordinary full plugin.

**What the copy is being used for.** Its own `FO4Edit_log.txt` shows the last session on 2026-12-11 21:14 in `[Quick Auto Clean] [Auto Load] [Auto Exit]` mode against `D:\Claude\_xedit_data\Data`. That sandbox holds 717 plugins (647 light, 70 full, 798 MB) and includes `servo.esp`, `paladin.esp` and `thedeepend.esp`, so it is a test subset - not the live 2,601-plugin order and not evidence about slot assignment in the real profile.

**Conclusion unchanged.** There is no switch, cap or array bound to patch on the plugin side, so there is nothing to "bypass". The only levers that change the number of loaded full plugins are static: merge (MERGEnasty), ESL-flag (Plugins Dubbed ESL), or drop plugins. Coyote's honest contribution is the audit/report that names which plugins are in which bucket, which is already built and needs no DLL change.

