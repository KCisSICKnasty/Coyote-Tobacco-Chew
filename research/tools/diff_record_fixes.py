import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, 'D:/Claude/MERGEnasty/src')
from mergenasty.esp.binary import load_plugin

SRC = Path('F:/Claude/Sources/Coyote record-fix sources')
DATA = Path('D:/SteamLibrary/steamapps/common/Fallout 4/Data')
OUT = Path(__file__).resolve().parents[1] / 'record-fix-diffs-2026-11-01.json'


def subs(rec):
    seen = defaultdict(int)
    out = {}
    for s in rec.subrecords:
        key = s.code.decode('latin-1') + ('#%d' % seen[s.code] if seen[s.code] else '')
        seen[s.code] += 1
        out[key] = s.data
    return out


def edid(rec):
    v = rec.find(b'EDID')
    return v.rstrip(b'\0').decode('latin-1') if v else ''


plugins = []
for p in sorted(SRC.rglob('*')):
    if p.suffix.lower() in ('.esp', '.esl', '.esm') and '_archives' not in p.parts:
        plugins.append(p)
need = defaultdict(set)
loaded = {}
for p in plugins:
    pl = load_plugin(p.read_bytes(), p.name)
    loaded[p] = pl
    for r in pl.iter_records():
        idx = r.form_id >> 24
        if idx < len(pl.masters):
            need[pl.masters[idx].lower()].add(r.form_id & 0xFFFFFF)
master_recs = {}
for name, ids in need.items():
    path = next((f for f in DATA.iterdir() if f.name.lower() == name), None)
    if path is None:
        continue
    m = load_plugin(path.read_bytes(), path.name)
    for r in m.iter_records():
        if r.form_id >> 24 == len(m.masters) and (r.form_id & 0xFFFFFF) in ids:
            master_recs[(name, r.form_id & 0xFFFFFF)] = r
report = []
for p, pl in loaded.items():
    entry = {'plugin': str(p.relative_to(SRC)), 'masters': pl.masters, 'esl': bool(pl.flags & 0x200), 'new_records': defaultdict(int), 'overrides': []}
    for r in pl.iter_records():
        idx = r.form_id >> 24
        sig = r.type.decode('latin-1')
        if idx >= len(pl.masters):
            entry['new_records'][sig] += 1
            continue
        master = pl.masters[idx]
        base = master_recs.get((master.lower(), r.form_id & 0xFFFFFF))
        row = {'type': sig, 'master': master, 'local_id': '%06X' % (r.form_id & 0xFFFFFF), 'edid': edid(r) or (edid(base) if base else ''), 'deleted': r.is_deleted()}
        if base is None:
            row['note'] = 'master record not found'
        else:
            a, b = subs(base), subs(r)
            changed = []
            for k in sorted(set(a) | set(b)):
                if a.get(k) != b.get(k):
                    va, vb = a.get(k), b.get(k)
                    changed.append({'field': k, 'vanilla': va.hex() if va is not None and len(va) <= 64 else (None if va is None else 'len%d' % len(va)), 'fixed': vb.hex() if vb is not None and len(vb) <= 64 else (None if vb is None else 'len%d' % len(vb))})
            if base.flags != r.flags:
                changed.append({'field': 'record_flags', 'vanilla': '%08X' % base.flags, 'fixed': '%08X' % r.flags})
            row['changes'] = changed
        entry['overrides'].append(row)
    entry['new_records'] = dict(entry['new_records'])
    report.append(entry)
OUT.write_text(json.dumps(report, indent=1))
for e in report:
    real = [o for o in e['overrides'] if o.get('changes')]
    itm = [o for o in e['overrides'] if o.get('changes') == []]
    print('%-70s new=%s ovr=%d changed=%d itm=%d' % (e['plugin'][:70], e['new_records'], len(e['overrides']), len(real), len(itm)))
