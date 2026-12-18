import sys, struct, re
plugins = sys.argv[1].split('|')
targets = []
for t in sys.argv[2:]:
    sig, fid = t.split(':')
    targets.append((sig.encode(), int(fid, 16) & 0xFFFFFF))
for path in plugins:
    data = open(path, 'rb').read()
    hits = []
    for sig, local in targets:
        for m in re.finditer(re.escape(sig), data):
            o = m.start()
            if o + 24 > len(data):
                continue
            fid = struct.unpack_from('<I', data, o + 12)[0]
            if fid & 0xFFFFFF == local:
                hits.append('%s:%08X' % (sig.decode(), fid))
                break
    print(path.split('\\')[-1], '->', hits or 'none')
