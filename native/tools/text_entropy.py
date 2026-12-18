import sys, struct, math, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from sigscan import sections
for exe in sys.argv[1:]:
    data = Path(exe).read_bytes()
    for name, va, vsize, raw, rsize, chars in sections(data):
        if name != '.text':
            continue
        blob = data[raw:raw + min(vsize, rsize)]
        sample = blob[:8 << 20]
        c = collections.Counter(sample)
        n = len(sample)
        h = -sum(v / n * math.log2(v / n) for v in c.values())
        prologues = blob.count(bytes.fromhex('48895C2408'))
        print('%-70s entropy=%.3f prologue48895C2408=%d size=%d' % (exe[-70:], h, prologues, len(blob)))
