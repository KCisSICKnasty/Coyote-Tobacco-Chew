import bisect
import struct
import sys
from pathlib import Path

ROOT = Path('F:/Claude/Sources/SICKnasty Merge/mods/Address Library for F4SE Plugins/F4SE/Plugins')
RUNTIMES = {'1.10.163': 'version-1-10-163-0.bin', '1.10.984': 'version-1-10-984-0.bin', '1.11.221': 'version-1-11-221-0.bin', '1.11.240': 'version-1-11-240-0.bin'}
_cache = {}


def table(runtime):
    if runtime not in _cache:
        data = (ROOT / RUNTIMES[runtime]).read_bytes()
        count = struct.unpack_from('<Q', data, 0)[0]
        pairs = struct.unpack_from('<%dQ' % (count * 2), data, 8)
        ids = pairs[0::2]
        offsets = pairs[1::2]
        assert all(ids[i] < ids[i + 1] for i in range(len(ids) - 1))
        _cache[runtime] = (ids, offsets)
    return _cache[runtime]


def resolve(runtime, ident):
    ids, offsets = table(runtime)
    i = bisect.bisect_left(ids, ident)
    if i < len(ids) and ids[i] == ident:
        return offsets[i]
    return None


if __name__ == '__main__':
    for rt in RUNTIMES:
        print(rt, [(a, None if resolve(rt, int(a)) is None else hex(resolve(rt, int(a)))) for a in sys.argv[1:]])
