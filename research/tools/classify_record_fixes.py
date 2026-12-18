import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, 'D:/Claude/MERGEnasty/src')
from mergenasty.esp.binary import load_plugin

HERE = Path(__file__).resolve().parents[1]
MODS = Path('D:/SICKnasty Suite/mods')
OVERLAP = {
    'UFO4P': MODS / 'Unofficial Fallout 4 Patch - UFO4P/unofficial fallout 4 patch.esp',
    'CFM': MODS / 'Community Fixes Merged/community fixes merged.esp',
    'Necessity': MODS / 'Necessity - Nexus Essentials Merged/necessity.esp',
    'NecessityAE': MODS / 'Necessity - Nexus Essentials Merged - Anniversary Edition/necessity.esp',
}
index = {}
for tag, path in OVERLAP.items():
    pl = load_plugin(path.read_bytes(), path.name)
    s = set()
    for r in pl.iter_records():
        idx = r.form_id >> 24
        if idx < len(pl.masters):
            s.add((pl.masters[idx].lower(), r.form_id & 0xFFFFFF))
    index[tag] = s
report = json.loads((HERE / 'record-fix-diffs-2026-11-01.json').read_text())
rows = []
for e in report:
    types = Counter(o['type'] for o in e['overrides'])
    masters = sorted({o['master'] for o in e['overrides']})
    hits = Counter()
    for o in e['overrides']:
        key = (o['master'].lower(), int(o['local_id'], 16))
        for tag, s in index.items():
            if key in s:
                hits[tag] += 1
    fields = Counter(c['field'].split('#')[0] for o in e['overrides'] for c in o.get('changes', []))
    placed = types.get('REFR', 0) + types.get('ACHR', 0) + types.get('NAVM', 0) + types.get('CELL', 0)
    verdict = 'convertible'
    if e['new_records']:
        verdict = 'adds new forms'
    elif placed:
        verdict = 'placed refs/cells'
    rows.append({'plugin': e['plugin'], 'verdict': verdict, 'new': e['new_records'], 'types': dict(types), 'masters': masters, 'fields': dict(fields), 'overlap': dict(hits), 'overrides': len(e['overrides'])})
(HERE / 'record-fix-classification-2026-11-01.json').write_text(json.dumps(rows, indent=1))
for r in rows:
    print('%-55s | %-17s | %-30s | %-28s | %s' % (r['plugin'].split('\\')[0][:55], r['verdict'], ','.join('%s%d' % kv for kv in r['types'].items())[:30], ','.join(m.replace('.esm', '') for m in r['masters'])[:28], ','.join('%s%d' % kv for kv in r['overlap'].items())))
