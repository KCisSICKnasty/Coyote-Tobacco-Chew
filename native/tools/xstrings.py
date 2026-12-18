import re
import struct
import subprocess
import sys

LLVM = 'F:/Claude/Sources/Tools/D root intake 2026-10-23/F4SE-Vibe/BethesdaGhidraScripts-git/tools/llvm/bin/llvm-objdump.exe'
EXE = 'D:/SteamLibrary/steamapps/common/Fallout 4/Fallout4.exe'
data = open(EXE, 'rb').read()
pe = struct.unpack_from('<I', data, 0x3C)[0]
n = struct.unpack_from('<H', data, pe + 6)[0]
opt = struct.unpack_from('<H', data, pe + 20)[0]
base = struct.unpack_from('<Q', data, pe + 24 + 24)[0]
sections = []
for i in range(n):
    o = pe + 24 + opt + i * 40
    vs, va, rs, ra = struct.unpack_from('<IIII', data, o + 8)
    sections.append((data[o:o + 8].rstrip(b'\0').decode(), va, max(vs, rs), ra))


def read(addr, size=96):
    rva = addr - base
    for name, va, sz, ra in sections:
        if va <= rva < va + sz:
            return name, data[rva - va + ra:rva - va + ra + size]
    return None, b''


def text(blob):
    s = blob.split(b'\0')[0]
    if len(s) >= 4 and all(32 <= c < 127 for c in s):
        return s.decode()
    w = blob.split(b'\0\0')[0]
    try:
        u = (w + b'\0').decode('utf-16-le').rstrip('\0')
        if len(u) >= 4 and all(32 <= ord(c) < 127 for c in u):
            return 'w:' + u
    except Exception:
        pass
    return None


def strings_in(start, stop):
    out = subprocess.run([LLVM, '-d', '--no-show-raw-insn', '-M', 'intel', '--start-address=%s' % start, '--stop-address=%s' % stop, EXE], capture_output=True, text=True).stdout
    found = []
    for line in out.splitlines():
        for m in re.findall(r'# (0x[0-9a-f]+)', line):
            sec, blob = read(int(m, 16))
            if sec in ('.rdata', '.data'):
                t = text(blob)
                if t:
                    found.append((line.split(':')[0].strip(), m, t))
    return found


if __name__ == '__main__':
    for row in strings_in(sys.argv[1], sys.argv[2]):
        print(*row)
