# Additional KC bug intake

Source reports are historical leads, not proof of current-runtime bugs or root causes. No assets or code admitted by these reports.

https://steamcommunity.com/app/377160/discussions/0/1637536330465931576/ — inspected first page. Leads: Vertibird dismount momentum, lost companions, settlement-terminal counts persisting across settlements. Comments disagree about causes and offer workarounds; reproduction/source review needed.

https://gamefaqs.gamespot.com/boards/164593-fallout-4/74099449 — inspected. Leads: Shipbreaker signal, Curie returning to Vault81, Silver Shroud upgrade/progression, invulnerable stranded Vertibird crew. Existing-mod checks and current-save reproduction are required before native scope.

https://fallout.fandom.com/wiki/Fallout_4_bugs — direct web fetch402, not treated as inspected. Home Plate replacement-bed ownership lead cross-checked with blueprint authors' documented ownership workaround; does not establish an irreversible perk loss.

https://www.nexusmods.com/fallout4/mods/73722 — existing turn-away correction, restricted modification/assets and no DP reuse. Independent implementation only. No restricted files downloaded or examined.

https://www.nexusmods.com/fallout4/mods/44798 — primary author describes loading and frame-rate/physics separation. Existing coverage to audit before adding a Coyote loading hook.

Latest four symptoms and acceptance cases: KC-PRIORITY-SYMPTOMS.json. The werewolf-code origin assertion for stretched companions remains unverified; do not publish it as engine fact. Boston crashes, skeleton stretching, corpse physics and generic elevator failures need separate reproductions rather than a single blanket patch.
