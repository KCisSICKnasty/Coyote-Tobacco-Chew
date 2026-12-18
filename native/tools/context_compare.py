import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from sigscan import sections

def window(exe, rva, before, after):
    data = Path(exe).read_bytes()
    for name, va, vsize, raw, rsize, chars in sections(data):
        if va <= rva < va + rsize:
            o = raw + rva - va
            return data[o - before:o + after]
    raise ValueError('rva outside sections')

def compare(ref, other, before, after):
    diffs = [i - before for i in range(len(ref)) if ref[i] != other[i]]
    return diffs

if __name__ == '__main__':
    spec = json.loads(Path(sys.argv[1]).read_text())
    out = {}
    for name, item in spec.items():
        before, after = item['before'], item['after']
        ref = window(item['reference'][0], int(item['reference'][1], 16), before, after)
        res = {}
        for exe, rva in item['targets']:
            w = window(exe, int(rva, 16), before, after)
            d = compare(ref, w, before, after)
            res[Path(exe).name + '@' + rva] = {'differing_offsets': d, 'count': len(d)}
        out[name] = res
    print(json.dumps(out, indent=1))
