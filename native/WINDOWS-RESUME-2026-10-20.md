# Windows continuation — 2026-10-20

Fixed `test_minimal.py` to locate the pinned LLVM tools relative to this workspace on both Windows and WSL. Windows uses the invoking Python executable; WSL retains the existing Windows Python bridge. Non-drive Linux paths fail explicitly. Tool hash checks remain mandatory. No production source, version, dependency, or default setting changed.

Verified with `py -3 "D:\Claude\coyote tobacco chew\native\test_minimal.py"`: compiler `/W4 /WX` passed; 12,240 signature mutations, 16 water memory mocks, 17 integrated laser memory mocks, Windows loader and metadata checks passed. These are synthetic tests, not game execution. Production DLL remains SHA256 `c9f2b00dc107aa796c6ac8275e2bbc615c412cbc7adcd4d00208d3cad6643a0a`.

Self-review: no comments added to scripts; original credits preserved; no DLL installation, MO2 profile/save edits, downloads or player package. INI backup is restored by the existing test harness. Game behavior, AE221/AE240 live patching and Addictol compatibility still need KC's isolated tests. Historical water-only claims in older handoff sections remain superseded by their dated top checkpoint.

Reusable lesson: the desktop Windows migration changes shell paths; use paths derived from `__file__` and branch only at the Windows-tool path boundary. Keep receipt/hash verification intact when changing launchers.
