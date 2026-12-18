import sys, struct, json, re, hashlib
from pathlib import Path

def sections(data):
    pe = struct.unpack_from('<I', data, 60)[0]
    count = struct.unpack_from('<H', data, pe + 6)[0]
    optsize = struct.unpack_from('<H', data, pe + 20)[0]
    out = []
    for i in range(count):
        o = pe + 24 + optsize + i * 40
        name = data[o:o + 8].split(b'\0')[0].decode('latin1')
        vsize, va, rsize, raw = struct.unpack_from('<IIII', data, o + 8)
        chars = struct.unpack_from('<I', data, o + 36)[0]
        out.append((name, va, vsize, raw, rsize, chars))
    return out

def compile_pattern(text):
    parts = text.split()
    rx = b''.join(b'.' if p in ('??', '?') else re.escape(bytes([int(p, 16)])) for p in parts)
    return re.compile(rx, re.S), len(parts)

def scan(exe, patterns):
    data = Path(exe).read_bytes()
    secs = sections(data)
    result = {'exe': exe, 'sha256': hashlib.sha256(data).hexdigest(), 'sections': [s[0] for s in secs], 'hits': {}}
    for name, text in patterns.items():
        rx, n = compile_pattern(text)
        hits = []
        for s in secs:
            if not s[5] & 0x20000000:
                continue
            blob = data[s[3]:s[3] + min(s[2], s[4])]
            for m in rx.finditer(blob):
                hits.append({'rva': '0x%X' % (s[1] + m.start()), 'bytes': blob[m.start():m.start() + n].hex()})
                if len(hits) > 8:
                    break
        result['hits'][name] = hits
    return result

if __name__ == '__main__':
    patterns = json.loads(Path(sys.argv[1]).read_text())
    report = [scan(exe, patterns) for exe in sys.argv[2:]]
    print(json.dumps(report, indent=1))
