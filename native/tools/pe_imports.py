import struct
import sys

EXE = 'D:/SteamLibrary/steamapps/common/Fallout 4/Fallout4.exe'


def load(path=EXE):
    d = open(path, 'rb').read()
    pe = struct.unpack_from('<I', d, 0x3C)[0]
    n = struct.unpack_from('<H', d, pe + 6)[0]
    opt = struct.unpack_from('<H', d, pe + 20)[0]
    base = struct.unpack_from('<Q', d, pe + 24 + 24)[0]
    sections = []
    for i in range(n):
        o = pe + 24 + opt + i * 40
        vs, va, rs, ra = struct.unpack_from('<IIII', d, o + 8)
        sections.append((va, max(vs, rs), ra))
    def off(rva):
        for va, size, ra in sections:
            if va <= rva < va + size:
                return rva - va + ra
        raise ValueError(hex(rva))
    imp_rva = struct.unpack_from('<I', d, pe + 24 + 112 + 8)[0]
    names = {}
    i = off(imp_rva)
    while True:
        oft, _, _, name_rva, ft = struct.unpack_from('<IIIII', d, i)
        if not name_rva:
            break
        dll = d[off(name_rva):d.index(b'\0', off(name_rva))].decode()
        k = 0
        while True:
            thunk = struct.unpack_from('<Q', d, off(oft or ft) + k * 8)[0]
            if not thunk:
                break
            if thunk >> 63:
                fn = 'ord%d' % (thunk & 0xFFFF)
            else:
                p = off(thunk & 0x7FFFFFFF) + 2
                fn = d[p:d.index(b'\0', p)].decode()
            names[base + ft + k * 8] = dll + '!' + fn
            k += 1
        i += 20
    return names


if __name__ == '__main__':
    names = load()
    for a in sys.argv[1:]:
        print(a, names.get(int(a, 16)))
