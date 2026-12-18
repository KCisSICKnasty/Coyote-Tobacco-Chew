import json, sys, collections
rows = json.load(open(sys.argv[1], encoding='utf-8'))
rules = [
    ('previs/combined-ref index (CELL XCRI/XPRI)', lambda r: r['sig'] == 'CELL' and ('XCRI' in r['path'] or 'XPRI' in r['path'])),
    ('face morph index (FaceGen data)', lambda r: 'Face morph' in r['message']),
    ('navmesh precut / door link', lambda r: r['sig'] == 'NAVM' or 'XNDP' in r['path']),
    ('reference group links (XRFG/RFGP)', lambda r: 'XRFG' in r['path'] or r['sig'] == 'RFGP'),
    ('script VMAD properties/aliases', lambda r: 'VMAD' in r['path']),
    ('condition: missing quest stage/alias', lambda r: ('Condition' in r['path'] or 'CTDA' in r['path']) and ('Quest Stage' in r['message'] or 'Quest Alias' in r['message'])),
    ('condition: NULL or unresolved parameter', lambda r: ('Condition' in r['path'] or 'CTDA' in r['path']) and ('NULL' in r['message'] or 'resolve' in r['message'] or 'Could not be resolved' in r['message'])),
    ('condition: FLST with invalid entry', lambda r: 'FLST contains invalid' in r['message']),
    ('scene/package alias or dialogue refs', lambda r: r['sig'] in ('SCEN', 'PACK')),
    ('quest alias links', lambda r: r['sig'] == 'QUST' and 'Alias' in r['path']),
    ('unknown enum bytes (AIDT, XBSD, etc.)', lambda r: 'Unknown:' in r['message']),
    ('NULL sound in actor/record sounds', lambda r: 'expected: SNDR' in r['message']),
    ('static collection NULL part (SCOL ONAM)', lambda r: r['sig'] == 'SCOL'),
    ('location removed refs (LCTN RCSR)', lambda r: r['sig'] == 'LCTN'),
    ('partial-form flag notes', lambda r: 'Partial Form' in r['message']),
]
buckets = collections.OrderedDict((name, [0, 0, []]) for name, _ in rules)
buckets['other'] = [0, 0, []]
for r in rows:
    for name, test in rules:
        if test(r):
            break
    else:
        name = 'other'
    b = buckets[name]
    b[0] += r['count']
    b[1] += 1
    if len(b[2]) < 3:
        b[2].append('%s %s | %s' % (r['sig'], r['path'], r['examples'][0][1][:70]))
for name, (n, g, ex) in buckets.items():
    print('%5d errors %3d groups  %s' % (n, g, name))
    if name == 'other':
        for e in ex: print('        ', e)
json.dump({k: {'errors': v[0], 'groups': v[1], 'examples': v[2]} for k, v in buckets.items()}, open(sys.argv[2], 'w', encoding='utf-8'), indent=1)
