# Audit - bransfl/MentatsF4SE vs Addictol v1.8.0 (2026-11-24)

## Status

**Rejected for Coyote port: 100% Addictol overlap / no unmerged fixes.**

## Provenance

- User-supplied link: https://github.com/bransfl/EngineFixesF4SE (301 redirect to https://github.com/bransfl/MentatsF4SE)
- Repo: bransfl/MentatsF4SE, MIT license, Nexus 91565 ("Mentats - F4SE")
- Nexus page states Mentats is discontinued and fully absorbed into Addictol (user-supplied audit summary, 2026-11-24; external refs: Nexus 91565 description/logs).

## Overlap assessment (user-supplied, 2026-11-24)

| MentatsF4SE module | Technical behavior | Addictol v1.8.0 coverage | Coyote verdict |
|---|---|---|---|
| Drop Many Items Fix | Fixes item voiding when dropping >32,767 items (0x7FFF) at once. | Covered (bManyItems / Add FFFF / Drop 7FFF Fix). | Skip (Addictol overlap). |
| Leveled List Crash Fix | Prevents CTDs when leveled lists exceed 255 entries. | Covered (integrated via Mentats consolidation into Addictol). | Skip (Addictol overlap). |
| Magic Effect Conditions Fix | Prevents magic effect condition updates from stalling (OG only). | Covered (integrated via Mentats consolidation into Addictol). | Skip (Addictol overlap). |
| Stolen Power Armor Ownership Fix | Grants proper ownership when entering stolen PA frames. | Covered (Stolen Power Armor Ownership module in Addictol). | Skip (Addictol overlap). |
| Workbench Sound Fix | Stops infinite "sewing machine" workbench audio loops on actors. | Covered (integrated via Mentats consolidation into Addictol). | Skip (Addictol overlap). |
| Encounter Zone Reset Fix | Removed in Mentats v1.0.6 because Buffout 4 NG v1.37.0+ already includes it. | Covered (Buffout 4 / Encounter Zones module in Addictol). | Skip (Addictol overlap). |

## Coyote guardrail decision

Do **not** port MentatsF4SE into Coyote. Zero unmerged fixes identified outside Addictol v1.8.0; porting would violate Coyote's Addictol non-overlap/coexist guardrail. MIT license would permit study, but there is no Coyote-appropriate fix to carry forward from this module set.