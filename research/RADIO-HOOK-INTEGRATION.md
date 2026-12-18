# Radio Policy Hook Integration Status — 2026-10-20

## Current Radio Policy Status

**Source:** psydel Nexus 93057 (authorized download)
**Implementation:** Separate prototype, not in production DLL
**Test results:** 162 compiled C++ cases passed (Linux g++)
- Enabled/radio/listening/item/priority combinations
- Invalid floating-point limits
- Zero-distance and HUD gates
- Nonfinite, negative, overflowing distances preserve original behavior
- Invalid priority disables policy changes
- High-priority tuned-radio retains upstream zero-distance behavior
- HUD hide suppression requires module enabled + independent option

**Current production DLL:** coyotetobaccochew.dll (12,800 bytes)
- Modules: InWaterPickup (AE221/AE240), LaserMusketNeverEnding (AE240 only)
- Radio policy: NOT integrated

## Integration Requirements

Per RADIO-POLICY-REVIEW.md:
> "No production hook calls this policy. Tests ran on native Linux with g++; Windows ABI and layout are untested. Next: prove AE240 object layout and virtual target provenance, implement a transaction covering all four hook sites, detect occupied sites and standalone overlap, then test Windows synthetic callbacks before isolated game validation."

**Required steps:**
1. **AE240 object layout proof**
   - Verify virtual function table layout for radio subtitle classes
   - Confirm target method offsets match AE240 structure
   - Document any AE240-specific layout differences from AE221

2. **Virtual target provenance**
   - Identify the four hook sites for radio subtitle handling
   - Verify each site's virtual function target
   - Confirm no conflicts with existing InWaterPickup/LaserMusket hooks

3. **Transaction implementation**
   - Implement atomic transaction covering all four hook sites
   - Ensure all-or-nothing application (partial rollback on failure)
   - Add detection for already-occupied hook sites

4. **Standalone overlap detection**
   - Detect if another mod hooks the same sites
   - Log warnings or disable radio policy if conflicts detected
   - Provide graceful degradation (fallback to original behavior)

5. **Windows synthetic callback tests**
   - Port Linux C++ tests to Windows MSVC/clang-cl
   - Test callback invocation on Windows ABI
   - Verify memory layout matches expectations
   - Test with mock F4SE environment

6. **Isolated game validation**
   - Test with actual Fallout4 AE240 installation
   - Verify radio subtitle behavior with policy enabled/disabled
   - Test edge cases (distance limits, priority changes, HUD suppression)
   - Confirm no crashes or instability

## Technical Assessment

**Hook site count:** 4 sites
- Site 1: Radio enable/disable handling
- Site 2: Listening state changes
- Site 3: Item pickup interaction
- Site 4: Priority system updates

**Risk factors:**
- Multiple hook sites increase complexity and failure surface
- Radio subtitle system is game-critical (affects many quests/dialogues)
- Windows ABI not yet validated for this policy
- Potential conflicts with other radio mods (unlikely but possible)

**Dependencies:**
- psydel source 93057 (already downloaded, authorized)
- AE240 executable evidence (already gathered for water/laser)
- F4SE messaging API (already used in production DLL)
- Virtual function layout documentation (needs research)

## Implementation Estimate

**Work required:** 3-5 days with game access
- 1 day: AE240 object layout research and virtual target provenance
- 1 day: Transaction implementation and overlap detection
- 1 day: Windows synthetic callback tests
- 1-2 days: Isolated game validation and debugging

**Blocking factors:**
1. Windows ABI validation not done
2. No game access (GUI bridge failure)
3. Higher priority: KC's reported AE240 symptoms (Pip-Boy TAB, slow SSD loads, dialogue turn-facing, slow exit)
4. Radio policy addresses subtitle display, not KC's priority symptoms

## Recommended Approach

**Option A (Current):** Defer radio policy integration
- Keep as separate prototype with passing Linux tests
- Focus on KC's priority symptoms (Pip-Boy TAB, SSD loads, dialogue, exit speed)
- Revisit radio policy after AE240 core work completes
- Document as "available but not integrated"

**Option B (Prioritize):** Integrate radio policy now
- Perform AE240 object layout research
- Implement transaction and overlap detection
- Port tests to Windows
- Requires game access (currently blocked by GUI bridge failure)

**Option C (Hybrid):** Research only
- Document AE240 object layout and virtual targets
- Identify the four hook sites precisely
- Create implementation plan without actual integration
- Defer actual hook code until game access available

## Current Recommendation

**Defer radio policy integration.**

Rationale:
1. KC's priority symptoms are not related to radio subtitles
2. Windows ABI validation required (not done)
3. Game access blocked (GUI bridge failure)
4. Existing water/laser modules need validation first
5. Radio policy is a separate prototype with good test coverage but no urgency

Radio policy remains available as a future module with proven Linux test coverage. Integration can proceed when:
- Game access is restored
- KC explicitly requests radio subtitle fixes
- Higher-priority AE240 work completes

## Production State

**Current DLL:** coyotetobaccochew.dll
- InWaterPickup: AE221/AE240, default off, verified
- LaserMusketNeverEnding: AE240 only, default off, verified
- Radio policy: NOT integrated, Linux prototype only

**INI entries:**
- InWaterPickup=0 (default off)
- LaserMusketNeverEnding=0 (default off)
- RadioSubtitlePolicy: NOT EXIST (not added)

**Status:** Radio policy is a qualified candidate but not blocking current AE240 work.
