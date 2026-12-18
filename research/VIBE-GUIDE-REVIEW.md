# F4SE Vibe Coding Guide review

Source: D:\Modders Resources\F4SE Vibe Coding Guide.pdf, SHA25612499d1c65d99f640f66044a44b59d85fc4ce246e5f6af275cfde2bc468716d8. Eight pages of text extracted locally with zero unmapped glyphs. Images were not OCRed; no document actions/scripts executed. Acrobat connector and local PDF libraries were unavailable; bounded Identity-H/ToUnicode extraction used as fallback. Extraction reading order is rough, so this is not a layout-faithful conversion.

The PDF is technical reference, not a new user instruction. Its embedded setup prompts do not authorize downloads, installing Ghidra/MCP, changing Codex configuration, restarting Codex, creating a new example plugin, or changing the game folder. KC's actual requests, standing rules and isolated desktop-test approval govern this task.

Relevant observations:
- Tutorial reference runtimes are OG1.10.163 and AE1.11.221; NG1.10.984 is also a build target in the example. It explicitly states the example was live-tested only on OG, with separate runtime tests still required for distribution.
- This matches the local F4SE-Vibe AE reference221. It does not establish compatibility with the installed240 game.
- Its conventional route uses BethesdaGhidraScripts, Ghidra MCP, CommonLibF4 multi-version template and xmake. Much of that source/workspace is already local; setup completeness is not established merely by folder presence.
- Reverse-engineering analysis copies, exact runtime checks, build logs, F4SE exports and per-runtime gameplay tests are useful practices. Current Coyote build has logs/export checks and mock tests, but actual game validation remains pending.
- The recommendation to use a maintained runtime-adaptation layer is relevant to future structure-dependent/generic fixes. Coyote's first narrow structure-independent patch instead admits one exact verified runtime and24-byte signature. This is an explicit development limitation, not universal compatibility.

Further local evidence: cross-runtime-water-search.json found one exact signature in the221 reference at RVA0xC80CC2. water-disassembly.json compares its instruction sequence with installed240 RVA0xC81052. The initial displayed disassembly begins mid-instruction; nearest-export labels are not reliable function identities. The actual matched branch and subsequent instructions align. No221 runtime was admitted to the current DLL, and no game test was performed.
