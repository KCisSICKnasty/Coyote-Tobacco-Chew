# Power Armor Third Person Aiming - Coyote scaffold (UNVERIFIED)

- **Date:** 2026-11-24
- **Status:** **SCAFFOLDED ONLY - NOT IMPLEMENTED / NO VERIFIED BYTES / DEFAULT OFF**
- **INI key:** [Fixes] PowerArmorThirdPersonAiming=0 (default off, unverified)
- **Coyote module:** Coyote::PowerArmorThirdPersonAiming() in 
ative/minimal/plugin.cpp (scaffold/log-only until verified)

## What is needed before implementation

1. **Verified game-binary evidence** for OG 1.10.163, NG 1.10.984, AE 1.11.191/1.11.221/1.11.240 (as applicable): exact RVA, function/signature, original bytes, patched bytes, and surrounding instruction context.
2. **Runtime Database / RD key decision:** Coyote reads 4rd-runtime.bin (Nexus 108394) via CoyoteRdb::Resolve; it does not author/ship RD. If the fix is a code patch, either add hardcoded RVA+signature per runtime (like InWaterPickup/LaserMusketNeverEnding) or identify/add an upstream RD symbol/key. **No RD key currently identified or verified for this fix.**
3. **Behavior confirmation:** confirm intended effect (allow aiming in third person while in power armor / remove forced first-person aim) and any side effects (camera, VATS, animation, weapon convergence).
4. **Addictol overlap check:** confirm Addictol v1.8.0 does not already cover this behavior before enabling/porting.
5. **Synthetic tests:** add signature classification/mutation tests once real bytes are known; current tests only cover scaffold gating/logging.

## Current local evidence

- Aspirational INI lists PowerArmorThirdPersonAiming=0 as unimplemented.
- No local research file with verified RVA/signature/bytes found in D:\Claude\coyote tobacco chew\research\.
- No f4rd-runtime.bin symbol/key identified for this fix.

## Guardrails

- Default OFF. No memory patch applied by scaffold.
- Do not claim game-tested or verified.
- If/when implemented, follow Coyote pattern: runtime gate, signature verify, VirtualQuery/VirtualProtect checks, atomic/validated write, FlushInstructionCache, rollback on failure, independent INI toggle.
