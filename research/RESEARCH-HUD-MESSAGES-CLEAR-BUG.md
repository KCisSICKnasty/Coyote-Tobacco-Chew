# HUDMessagesFix / ClearHUDMessages - Clean-Room Research

## Status
**NOT 100% VERIFIED. No patch wired.** Clean-room research only (110891-inspired). Local HUDMessagesFix archives remain quarantined: no bytes, code, symbols, or binaries copied/inspected for implementation.

## Goal
Locate the engine callsite that clears HUD messages when Workshop/Examine menus open (the 110891 "HUD stuck" symptom), with verified AE 1.11.221.0 and AE 1.11.240.0 RVAs/signatures and Addictol overlap check.

## Local Binaries (read-only)
- AE 1.11.240.0: `D:\SICKnasty Suite\plugins\data\RootBuilder\DSteamLibrarysteamappscommonFallout_4\1_11_240_0\Backup\Fallout4.exe` (55,343,016 B, SHA256 `fdcef37a...6072f8`)
- AE 1.11.221.0: `D:\SICKnasty Suite\plugins\data\RootBuilder\DSteamLibrarysteamappscommonFallout_4\1_11_221_0\Backup\Fallout4.exe` (55,293,864 B, SHA256 `428f9996...3218b61`)

## AE 1.11.240.0 String/Xref Evidence (pinned LLVM objdump + Python PE scan)

### Relevant strings
| String | File Off | RVA | Section | Notes |
|---|---:|---:|---|---|
| `ClearHUDMessagesEvent@@@@` | 0x2fdc2ec | 0x2fde6ec | .data | BSTGlobalEvent RTTI/type name; no plain `ClearHUDMessages\0` C string found |
| `WorkshopMenu` | 0x271c818 | 0x271e018 | .rdata | Scaleform menu name (also .data copy at 0x2f2e6a0) |
| `ExamineMenu` | 0x271c4b0 | 0x271dcb0 | .rdata | Scaleform menu name (also .data copy at 0x2f2c750) |
| `WorkbenchMenu` | 0x24fff9d | 0x250179d | .rdata | Related menu name |
| `HUDMenu` | 0x25acf78 | 0x25ae778 | .rdata | HUD menu name |
| `HUDMessages:Interface` | 0x252f27d | 0x2530a7d | .rdata | Scaleform interface string; no LEA rip-rel xref found |
| `ShowHUDMessages:Interface` | 0x252f279 | 0x252f279 | .rdata | Scaleform interface string; no LEA rip-rel xref found |

### Menu registration/handler trace (AE240)
- `0x140a6c669` (`48 8d 15 e0 00 4c 02`, LEA rdx,[rip+0x24c00e0]) refs `.data` `WorkshopMenu` (VA 0x142f2c750). Function registers callback `0x140a70cf0` via `call 0x141a826d0` (singleton/menu registrar pattern).
- `0x140b36ab9` (`48 8d 15 e0 7b 3f 02`) refs `.data` `ExamineMenu` (VA 0x142f2e6a0). Registers callback `0x140b38fa0` via same registrar.
- `WorkshopMenu` callback `0x140a70cf0`: obtains UI object, calls `0x140a5d990` (large handler/ctor-like path; not fully disassembled).
- `ExamineMenu` callback `0x140b38fa0`: obtains UI object, calls `0x140b2a0d0`.

### HUDMenu string refs (AE240)
- `0x14104e4c0`: LEA rcx, HUDMenu (0x1425ae778)
- `0x141a872a5`: LEA rdx, HUDMenu (0x1425ae778) in BSFixedString init

## What Is Missing (blocks 100% verification)
1. **Exact clear callsite not located.** No plain `ClearHUDMessages` C string; `ClearHUDMessagesEvent` exists only as RTTI in .data. Need deeper xref from event dispatch / HUD message manager vfunc / Scaleform Invoke path.
2. **AE 1.11.221.0 cross-check not completed** for candidate callsite (none found).
3. **16-byte signature + RVA uniqueness** not established.
4. **Addictol v1.8.0 overlap check** not possible without callsite.
5. **No game test** (and no patch should be wired).

## Guardrails
- Do not inspect/copy HUDMessagesFix.dll (Nexus 110891) code/bytes. Quarantine remains active.
- Do not wire a patch without verified AE221/AE240 RVAs+signatures, uniqueness, Addictol overlap check, and rollback-safe behavior.
- Default must remain OFF if ever implemented.

## Next Step
Disassemble `0x140a5d990` / `0x140b2a0d0` fully and follow calls to HUD/Scaleform message manager; alternatively trace `ClearHUDMessagesEvent` BSTGlobalEvent dispatch/sink registration in .data vtables/RTTI. Cross-check AE221 once a candidate is found.
