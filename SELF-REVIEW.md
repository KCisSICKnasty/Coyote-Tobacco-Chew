# Development self-review — 2026-10-18

## Verified checkpoint - 2026-12-01 (supersedes every earlier checkpoint)

Build: native/build/ae240-development/coyotetobaccochew.dll, 33,792 B, SHA256 8BA077579A13CE645BBF9A0F315ED9D7057BF949D25181CA492184E79A7F0ACD (reproducible). Zipped to outputs: F:\Claude\Claude outputs\Coyote Tobacco Chew\Coyote Tobacco Chew 1.0.0.zip, SHA256 2C8524D0DC02DF54BECD5CD89ECAD160AB31C485512CB6158A33614124F81737, with Tester notes.txt beside it. Never loaded in a game.

Coverage: AE221/AE240 every module; NG984 InWaterPickup, LaserMusketNeverEnding, QuestMarkerLimitFix; OG163 InWaterPickup only. RecordFixes AE only. Details: research/OG-NG-PORT-2026-12-01.md.

Self-review changes: every switch now defaults to 0, RecordFixes included (they are unvalidated in game; planned defaults stay in build/record-fixes-plan.json). Removed the empty PowerArmorThirdPersonAiming scaffold. Stripped comments from source and tests. RecordFixes gated to AE layouts. The log resets each launch with a banner naming the runtime. The build script runs on Windows and writes a comment-free INI.

Tests: 12,240 water mutations, 369 quest-marker mutations, 14 quest-marker, 16 water and 17 laser mock scenarios, 8 runtime site-table cases, 42 record-engine cases, 11 batch-3 cases, PE audit, FOMOD Validator (green, 0 rows), Vortex XML, seq audit. All synthetic.

Open: game tests on all four runtimes; OG Laser/quest-marker RE; NG/OG record layouts; EQUP MiddleHand fix (research/XEDIT-LOG-ENGINE-CANDIDATES-2026-12-01.md); request register questions (research/REQUESTED-FEATURES-REGISTER-2026-12-01.md).

## Verified checkpoint — 2026-10-19

Current Coyote development DLL: `native/build/ae240-development/coyotetobaccochew.dll`, 12,800 bytes, SHA256 `c9f2b00dc107aa796c6ac8275e2bbc615c412cbc7adcd4d00208d3cad6643a0a`. Two compiled, default-off modules: InWaterPickup (AE221/AE240) and LaserMusketNeverEnding (AE240 only). No OG/NG support, game test, installation, release, performance module or plugin-limit expansion. Historical water-only/prototype-only statements below describe earlier builds and are superseded by this checkpoint.

Latest verification: 12,240 water signature mutations, 16 water mock-memory scenarios, 17 integrated laser mock-memory scenarios, Windows loader/metadata checks and PE audit passed. Separate laser evidence: 23 compiled trampoline callback cases (including production cached-handle capture), 19 Windows memory-page cases, 4,108 synthetic x64 thunk executions and 14 commit scenarios. These are synthetic tests, not game validation. F4SE handle is captured during Load and reused for later pool allocation; no late GetPluginHandle call. Laser errors distinguish failed protection restoration and unverified rollback flush from a clean skip.

Credits: psydel, F4SE Team, Nukem9. Both switches remain 0. Preserve `native/build/water-only-verified-backup`. Do not remove Necessity/CCCCC workarounds. Addictol compatibility still requires hook/behavior and isolated-game validation. CommonLib poison source remains separate and uncompiled.

Latest supplied AGENTS instructions require explicit per-file download approval (name/source/size); older blanket-download notes are superseded. No new downloads for this build.

This is an internal development artifact, not a shipped player release.

Passed: build with /W4 /WX using installed pinned tools; real Windows DLL loading; exact F4SE metadata size/allowlist;12,240 native signature mutation cases;16 mocked memory scenarios; PE imports/exports and ASLR/DEP verification; private credential copy check. Production DLL exposes only three F4SE exports and imports only KERNEL32. Test harness DLLs are separate and must never enter a player package.

Would fix/finish before shipping:
- Real AE221 and AE240 F4SE/game validation is still required. Mock OS calls cannot prove actual engine semantics or multi-plugin compatibility.
- Only one opt-in water-pickup module is compiled; the poison data draft and every other candidate remain separate/uncompiled/research. Do not market the candidate count as delivered fixes.
- OG/NG compatibility remains unimplemented for this build. It rejects them rather than using unverified RVAs. Future versions likewise rejected.
- No generic Addictol compatibility claim yet: expected-byte checks and standalone detection reduce risk, but exact current Addictol/runtime tests are required.
- Live patch protection/cache failures are reported as errors; full process-level recovery is not validated. Avoid releasing until reviewed under a real debugger/test game.
- SDK-independent Windows/F4SE ABI declarations are statically asserted and exercised in a mock loader but need maintained ABI evidence. The no-CRT target has no security cookie; explicit bounded static buffers, ASLR/DEP and restricted startup work reduce scope but do not replace review.
- Logging beside the DLL may fail on read-only mod installations; development behavior is silent on logger failure. Final release needs a verified writable F4SE log destination.
- No save repair, quest-stage watchdog, ESP limit lift, CC master dependency or installed game modification has been delivered.
- Permissions review is incomplete for most of the190-source pool. New native ports must preserve credits and exact licence/DP conditions, plus underlying third-party rights.

Handoff is local and current; no project was sent to external agent services. KC directs interleaved Suite work, carrying the two unanswered GLOSS requests captured from Claude's post-limit session.
