# OG/NG Support Feasibility Assessment — 2026-10-20

## Current Status

**Production DLL:** coyotetobaccochew.dll (12,800 bytes, SHA256 c9f2b00dc107aa796c6ac8275e2bbc615c412cbc7adcd4d00208d3cad6643a0a)
- Target: AE221 (1.11.221.0) and AE240 (1.11.240.0) only
- Modules: InWaterPickup (default off), LaserMusketNeverEnding (default off, AE240 only)
- Build: Verified 12,240 signature mutations, 16 water mock-memory scenarios, 17 laser scenarios

## OG/NG Runtime Versions

**OG (Original Game):** 1.10.163.0
- Required: Clean, non-packed executable evidence (Fallout4.exe from this version)
- Availability: KC may own via Reliquary (Steam depot downloader)
- Evidence needed: Exact 24-byte signature at proposed hook sites, version-specific offsets
- Current status: No executable evidence gathered, no RVA tables created

**NG (Next-Gen):** 1.10.984.0
- Required: Clean, non-packed executable evidence
- Availability: KC may own via Reliquary
- Evidence needed: Exact 24-byte signature at proposed hook sites, version-specific offsets
- Current status: No executable evidence gathered, no RVA tables created

## Implementation Requirements

Per HANDOFF.md:
> "Resolve clean, non-packed OG163 and NG984 executable evidence from already-owned files before adding runtime patch tables. No wildcard RVA assumptions."

**Required before implementation:**
1. Obtain clean Fallout4.exe from 1.10.163.0 (OG)
2. Obtain clean Fallout4.exe from 1.10.984.0 (NG)
3. Extract 24-byte signatures at proposed hook sites for each version
4. Create version-specific RVA tables (no wildcards)
5. Verify signature uniqueness and stability
6. Add runtime detection logic (version check before patch application)
7. Test each version independently (requires separate game installations)
8. Add INI switches for OG/NG support (independent from AE221/AE240)

## Feasibility Assessment

**Technical feasibility:** HIGH
- F4SE version detection APIs exist
- Signature-based patching already proven for AE221/AE240
- Reliquary can download specific Steam depot versions
- No architectural barriers to multi-version support

**Resource requirements:** MEDIUM
- Need OG and NG game installations for testing
- Need clean executables for signature extraction
- Need separate test profiles for each version
- Need version-specific test suites

**Permission/license:** N/A
- Native patching of game executable does not redistribute assets
- Coyote DLL is independent of game version-specific code
- No third-party assets or code copied

**Risk assessment:** LOW
- Version detection prevents cross-version patch application
- Signature matching prevents false positives
- Default-off switches prevent forced activation
- Can ship with OG/NG disabled until validated

## Blocking Factors

1. **No executable evidence:** OG163 and NG984 executables not yet extracted/signature-scanned
2. **No test installations:** OG and NG game installs not set up for validation
3. **No KC direction:** KC has not explicitly requested OG/NG support as a priority
4. **Higher priorities:** KC priority symptoms (Pip-Boy TAB, slow SSD loads, dialogue turn-facing, slow exit) are AE240-specific

## Recommended Approach

**Option A (Current):** Defer OG/NG support
- Focus on AE240 fixes for KC's reported symptoms
- OG/NG support remains documented as feasible but not implemented
- Revisit if KC explicitly requests it or if AE240 work completes

**Option B (Implement):** Add OG/NG support
- Use Reliquary to download OG163 and NG984 executables
- Extract signatures and create RVA tables
- Implement version detection and conditional patching
- Test on OG and NG installations
- Ship with OG/NG disabled by default

**Decision required from KC:**
- Is OG/NG support a priority, or should focus remain on AE240?

## Conclusion

OG/NG support is technically feasible but requires:
- Executable evidence from OG163 and NG984
- Separate game installations for testing
- Version-specific signature tables
- KC direction on priority

Current production DLL is AE221/AE240 only. Implementing OG/NG would expand target runtimes but does not block current AE240 work.
