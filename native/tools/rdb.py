import struct
import sys
from pathlib import Path

DEFAULT = Path('D:/SICKnasty Suite/mods/Runtime Database/F4SE/Plugins/f4rd-runtime.bin')
MAGIC = b'F4RDBIN\0'


class RuntimeDatabase:
    def __init__(self, path=DEFAULT):
        data = Path(path).read_bytes()
        start = 0
        if data[:8] != MAGIC:
            count = struct.unpack_from('<Q', data, 0)[0]
            start = 8 + count * 16
            assert data[start:start + 8] == MAGIC
        self.b = memoryview(data)[start:]
        b = self.b
        major, minor, hsize = struct.unpack_from('<HHI', b, 8)
        assert major == 1 and minor <= 5 and hsize == 112 and struct.unpack_from('<I', b, 20)[0] == 0x01020304
        assert struct.unpack_from('<Q', b, 96)[0] == len(b)
        self.minor = minor
        self.records, self.aliases, self.known = struct.unpack_from('<III', b, 24)
        self.rec_off, self.alias_off, self.known_off = struct.unpack_from('<QQQ', b, 48)

    def record(self, i):
        return struct.unpack_from('<QIIIIIII', self.b, self.rec_off + i * 40)

    def find(self, ident, version):
        lo, hi = 0, self.aliases
        while lo < hi:
            mid = (lo + hi) // 2
            if struct.unpack_from('<Q', self.b, self.alias_off + mid * 24)[0] < ident:
                lo = mid + 1
            else:
                hi = mid
        hits = []
        i = lo
        while i < self.aliases:
            aid, v0, v1, v2, v3, rec, flags = struct.unpack_from('<Q4HII', self.b, self.alias_off + i * 24)
            if aid != ident:
                break
            hits.append(((v0, v1, v2, v3), rec, flags))
            i += 1
        for scoped in (0, 1):
            for v, rec, flags in hits:
                if (flags & 1) == scoped and (v == version if not scoped else v[:2] == version[:2]):
                    return rec
        lo, hi = 0, self.records
        while lo < hi:
            mid = (lo + hi) // 2
            if struct.unpack_from('<Q', self.b, self.rec_off + mid * 40)[0] < ident:
                lo = mid + 1
            else:
                hi = mid
        if lo < self.records and struct.unpack_from('<Q', self.b, self.rec_off + lo * 40)[0] == ident:
            return lo
        return None

    def known_rva(self, ident, version):
        rec = self.find(ident, version)
        if rec is None:
            return None, 'unknown id'
        _, _, _, first, count, _, _, _ = self.record(rec)
        for k in range(first, first + count):
            v = struct.unpack_from('<4H', self.b, self.known_off + k * 16)
            rva = struct.unpack_from('<I', self.b, self.known_off + k * 16 + 8)[0]
            if v == version:
                return rva, 'known'
        return None, 'no known rva for version'


if __name__ == '__main__':
    db = RuntimeDatabase()
    print('records', db.records, 'aliases', db.aliases, 'known', db.known, 'minor', db.minor)
    for ver in ((1, 10, 163, 0), (1, 10, 984, 0), (1, 11, 221, 0), (1, 11, 240, 0)):
        print(ver, [(i, (lambda r: (hex(r[0]) if r[0] is not None else None, r[1]))(db.known_rva(int(i), ver))) for i in sys.argv[1:]])
