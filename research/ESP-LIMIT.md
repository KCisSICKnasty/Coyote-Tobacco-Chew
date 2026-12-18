# ESP limit expansion — feasibility investigation

KC explicitly requested attempting this if possible on 2026-10-18. This remains in Coyote's experimental research scope. No cap was changed and no existing game/save was tested past its supported limit.

## Verified locally

`F4SE-Vibe\BethesdaGhidraScripts\extern\CommonLibF4\include\RE\T\TESFile.h` stores the full compile index as `std::uint8_t`. `TESDataHandler.h` encodes it with `compileIndex << 24`, and encodes a light-plugin index with `smallFileCompileIndex << 12`. These are source-level observations, not disassembly validation of every game version.

`plugin_limit_probe.py` tests the collision consequences of that encoding. Slots 00–FD supply 254 namespaces including the base game and DLC. A full plugin using FE would overlap light-plugin FormIDs; FF is used for dynamic references; attempting an index above the byte range cannot produce a distinct ordinary 32-bit FormID. Merely increasing an array size or replacing a count comparison therefore does not establish a safe uncap.

## Possible research routes

- Runtime virtual merging: map multiple source plugin identities into a reserved namespace before form loading. This would require stable mapping, complete reference translation and save serialization, not merely a larger plugin array.
- Virtual light-slot allocation: assess whether eligible form sets could be mapped while preserving original plugin names and local-ID lookup. This does not automatically accommodate arbitrary full plugins or their worldspace/previs data.
- A new identifier scheme would affect the engine and all consumers expecting the current ABI. Treat this as a separate major reverse-engineering effort until evidence proves otherwise.

No route is selected or implemented. Do not advertise an ESP-limit lift, enable unchecked overflow, rewrite existing saves, repurpose FF, or claim that Addictol's BA2 archive-limit patch solves this problem. Existing ESL compliance and MERGEnasty remain the current operational tools; KC has not asked to modify the live load order in this cleanup.

## External references

- LOOT's load-order model: https://loot.github.io/docs/help/introduction-to-load-orders/
- Engine-limit discussion, secondary to direct source inspection: https://www.nexusmods.com/fallout4/articles/6251
- Existing native source reference: https://github.com/libxse/commonlibf4
- Addictol reference: https://www.nexusmods.com/fallout4/mods/84214

## Required proof before a release claim

Demonstrate distinct loaded identities above the existing full-plugin namespace, correct GetFormFromFile/LookupForm behavior, every translated reference class, round-trip save/load, changed load order, missing masters, light/full interoperation, F4SE co-saves and third-party native consumers, all on OG/NG/AE. No such proof exists yet.
