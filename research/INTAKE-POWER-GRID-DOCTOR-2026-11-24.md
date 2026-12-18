# Intake - PowerGridDoctor (research/reference lead)

- **Date:** 2026-11-24
- **Source:** https://github.com/eblettry/PowerGridDoctor
- **Author/repo:** eblettry/PowerGridDoctor (public GitHub repo)
- **License:** **GPL-3.0-or-later** (repo states GPL-3.0; CommonLibF4 dependency requires GPL-compatible terms). `include/F4SEMenuFramework.h` noted as MIT from F4SEMenuFrameworkExample.
- **Scope observed:** F4SE plugin for Fallout 4 that scans workshop power grids for dead/missing/deleted-object references (grid node keys, node connections, `loadGameData`, powered list, `ExtraPowerLinks`) and can repair/remove bad references. Optional F4SE Menu Framework UI. Claims one DLL for OG 1.10.163, NG 1.10.984, AE 1.11.x via Dear-Modding-FO4 CommonLibF4; AE 1.11.221 tested in-game per README, OG/NG untested per README.
- **Local evidence:** GitHub page fetched 2026-11-24. No local source/archive downloaded or inspected beyond README page. No integration performed.

## Coyote fit / guardrails

- **Reference/candidate-audit lead only.** Functionally adjacent to workshop/power-grid reliability, but not a direct overlap with Coyote's current record-fix/engine-patch bug-fix scope.
- **GPL-3.0 copyleft blocks casual code merge** into Coyote. No code/assets copied. Any reuse/port would require explicit GPL-compliant direction from KC and separate overlap/permission/runtime review.
- **Coexistence/interoperability note:** if Coyote ever touches workshop/power-grid behavior, audit for overlap/conflict with Workshop Framework PowerGridTools and PowerGridDoctor behavior. No such Coyote module exists now.
- **No download/integration** performed. No game test/installation claims.