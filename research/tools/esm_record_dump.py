import sys, struct, zlib
path = sys.argv[1]
want = {}
for t in sys.argv[2:]:
    sig, fid = t.split(':')
    want[(sig.encode(), int(fid, 16))] = t
data = open(path, 'rb').read()
def walk(o, end):
    while o < end:
        sig = data[o:o+4]
        size = struct.unpack_from('<I', data, o + 4)[0]
        if sig == b'GRUP':
            walk(o + 24, o + size)
            o += size
            continue
        flags, fid = struct.unpack_from('<II', data, o + 8)
        body = data[o + 24:o + 24 + size]
        if (sig, fid) in want:
            if flags & 0x40000:
                body = zlib.decompress(body[4:])
            print('==', want[(sig, fid)], 'flags=%08X' % flags)
            p = 0
            while p < len(body):
                s = body[p:p+4].decode('latin1'); n = struct.unpack_from('<H', body, p + 4)[0]
                v = body[p+6:p+6+n]
                print('  ', s, n, v.hex(), v.decode('latin1', 'replace') if s in ('EDID', 'FULL') else '')
                p += 6 + n
        o += 24 + size
walk(0, len(data))
