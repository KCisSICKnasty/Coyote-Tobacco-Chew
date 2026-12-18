# Radio subtitle policy review — 2026-10-19

Separate prototype only. Existing approved psydel source 93057 is the behavior reference; original source remains unchanged. Credits: psydel, F4SE Team, Nukem9; new implementation kcissicknasty.

162 compiled C++ cases passed: enabled/radio/listening/item/priority combinations, invalid floating-point limits, zero-distance and HUD gates. Nonfinite, negative and overflowing maximum distances preserve the original engine distance path. Invalid priority disables policy changes. The high-priority tuned-radio case retains the upstream zero-distance behavior. Ordinary radio priority behavior is preserved, including priority changes when a station is not tuned. HUD hide suppression now requires the module enabled as well as the independent option; upstream handlers only check the HUD setting.

No production hook calls this policy. Tests ran on native Linux with g++; Windows ABI and layout are untested. Next: prove AE240 object layout and virtual target provenance, implement a transaction covering all four hook sites, detect occupied sites and standalone overlap, then test Windows synthetic callbacks before isolated game validation. Never reinterpret the pure-policy tests as pointer safety or gameplay proof. Keep both current production fixes default off; no new INI entry advertises radio support yet.
