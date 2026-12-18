import json, collections, re, sys
src = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else None
d = json.load(open(src, encoding='utf-8'))
base = [k for k in d if re.match(r'(?i)^(fallout4\.esm|dlc.*\.esm|cc.*\.es[lm])$', k)]
groups = collections.Counter()
examples = collections.defaultdict(list)
for plugin in base:
    for rec, errs in d[plugin]['records']:
        m = re.search(r'\[(\w{4}):([0-9A-F]{8})\]', rec)
        sig = m.group(1) if m else '?'
        for e in errs:
            path, _, msg = e.partition(' -> ')
            msg = re.sub(r'\[[0-9A-F]{8}\]', '[ID]', msg)
            msg = re.sub(r'\[\d+\]', '[N]', msg)
            msg = re.sub(r'"[^"]*"', '"X"', msg)
            parts = path.split(' \\ ')
            key = (sig, ' \\ '.join(parts[1:4]), msg[:100])
            groups[key] += 1
            if len(examples[key]) < 4:
                examples[key].append([plugin, rec, e])
rows = [{'count': n, 'sig': k[0], 'path': k[1], 'message': k[2], 'examples': examples[k]} for k, n in groups.most_common()]
print(len(base), 'base/DLC/CC plugins,', sum(groups.values()), 'errors,', len(rows), 'groups')
for r in rows[:70]:
    print(r['count'], '|', r['sig'], '|', r['path'], '|', r['message'], '|', r['examples'][0][0], r['examples'][0][1][:60])
if out:
    json.dump(rows, open(out, 'w', encoding='utf-8'), indent=1)
