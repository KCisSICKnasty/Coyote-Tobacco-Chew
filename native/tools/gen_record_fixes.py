import json
import struct
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, 'D:/Claude/MERGEnasty/src')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mergenasty.esp.binary import load_plugin
import addrlib
from layout_assert import assert_fix_layouts

NATIVE = Path(__file__).resolve().parents[1]
SRC = Path('F:/Claude/Sources/Coyote record-fix sources')
EXTRA_SRC = [Path('F:/Claude/Sources/Imported Donor Mods')]
DATA = Path('D:/SteamLibrary/steamapps/common/Fallout 4/Data')
PLUGINS = ['Fallout4.esm', 'DLCRobot.esm', 'DLCworkshop01.esm', 'DLCCoast.esm', 'DLCworkshop02.esm', 'DLCworkshop03.esm', 'DLCNukaWorld.esm']
FORM_TYPE = {'GLOB': 0x0B, 'ARMO': 0x1D, 'CONT': 0x1F, 'PERK': 0x26, 'WEAP': 0x2B, 'NPC_': 0x2D, 'LVLN': 0x2E, 'LVLI': 0x38, 'MATT': 0x66, 'IPCT': 0x67, 'OTFT': 0x80}
LL_BASE = {'LVLI': 0x68, 'LVLN': 0x68}
OP_SCALAR, OP_FORMPTR, OP_LL_REPLACE, OP_LL_REMOVE, OP_ARR_REPLACE, OP_CONT_REPLACE, OP_FLAGS, OP_CONT_APPEND = 1, 2, 3, 4, 5, 6, 7, 9
RUNTIME_KEYS = {'1.11.240': 0x010B0F00, '1.11.221': 0x010B0DD0, '1.10.984': 0x010A3D80}
IDS = {'GetFormByNumericID': (796114, 2193092, 2193092), 'DataHandler': (711558, 2688883, 4796135), 'MemorySingleton': (343176, 2193197, 4471522), 'MemoryAllocate': (652767, 2267872, 2267872)}
SPEC = [
    ('CaravanGuardUnderArmor', 'Bug Fix - Caravan Guard Under Armor', 'rsm000rsm', 1),
    ('TrapperUnderArmor', 'Bug Fix - Trapper Under Armor', 'rsm000rsm', 1),
    ('BunkerHillVendors', 'Bunker Hill Vendors Fix - Kay and Joe Savoldi Actually Sell Things-68536-v1', 'Babaloo321', 1),
    ('GasMaskHat', 'Gas Mask Hat Fix', 'leafonthewind', 1),
    ('SettlerUnderArmor', 'Immersion Fix - Settler Underarmor', 'rsm000rsm', 1),
    ('NoBoSLootFromForged', 'No Brotherhood of Steel Loot From the Forged', 'Glitchfinder', 1),
    ('TechnicalDocumentsEarly', 'Technical Documents from the beginning', 'ledzepiv', 1),
    ('UnRandomizedWorkshopTurrets', 'Un-Randomized Workshop Turrets', 'Yukichigai', 1),
    ('BuoyancyFixes', 'Buoyancy Fixes', 'LeahTheUnknown', 1),
    ('CreatureUnarmedReach', 'Creature Cowardly Fix v1.0', 'Ghostrider231', 1),
    ('NPCsUseJunkJet', 'NPCs use Junk Jet Fix', 'TheJollyKraut', 1),
    ('FixIPCTAssaultronClawVsFleshDecal', 'Assaultron Melee Impact Fix', 'JinAndHaze', 0),
    ('LeveledRelaySynths', 'Leveled Relay Synths', 'Lystraeus', 1),
    ('BradleeKeepsOwnName', 'Bug Fix - Bradlee', 'rsm000rsm', 1),
    ('WeavesWithoutRailroad', 'Robco Patcher - Weaves - No Railroad', 'Zell', 0),
    ('FixPERKWiredReflexesPlayable', 'Wired Reflexes-11680-1-0', 'Nexus 11680', 0),
]


def plugin_files(folder):
    roots = [SRC]
    roots.extend(EXTRA_SRC)
    for root in roots:
        base = root / folder
        if base.exists():
            return [p for p in base.rglob('*') if p.suffix.lower() in ('.esp', '.esl', '.esm')]
    return []


master_cache = {}


def master_record(name, local):
    if name not in master_cache:
        path = next(f for f in DATA.iterdir() if f.name.lower() == name.lower())
        m = load_plugin(path.read_bytes(), path.name)
        own = len(m.masters)
        master_cache[name] = {r.form_id & 0xFFFFFF: (r, m.masters + [path.name]) for r in m.iter_records() if r.form_id >> 24 == own}
    return master_cache[name].get(local)


def ref(fid, masters):
    name = masters[fid >> 24] if (fid >> 24) < len(masters) else None
    if name is None or name.lower() not in [p.lower() for p in PLUGINS]:
        raise ValueError('form 0x%08X from %s is not a base-game/DLC master' % (fid, name))
    return [p.lower() for p in PLUGINS].index(name.lower()), fid & 0xFFFFFF


def lvlo(rec, masters):
    out = []
    for d in rec.find_all(b'LVLO'):
        level, fid, count = struct.unpack_from('<H2xIH', d, 0)
        out.append((ref(fid, masters), level, count))
    return out


def formlist(data, masters):
    return [ref(x, masters) for x in struct.unpack('<%dI' % (len(data) // 4), data)] if data else []


def cnto(rec, masters):
    return [(ref(struct.unpack_from('<I', d, 0)[0], masters), struct.unpack_from('<i', d, 4)[0]) for d in rec.find_all(b'CNTO')]


def diff_pairs(old, new):
    oc, nc = Counter(old), Counter(new)
    removed = list((oc - nc).elements())
    added = list((nc - oc).elements())
    return removed, added


def build():
    ops = []
    groups = []
    unsupported = []
    for gi, (key, folder, credit, default) in enumerate(SPEC):
        groups.append({'key': key, 'credit': credit, 'default': default, 'source': folder})
        for path in plugin_files(folder):
            pl = load_plugin(path.read_bytes(), path.name)
            pm = pl.masters + [path.name]
            for r in pl.iter_records():
                sig = r.type.decode()
                if (r.form_id >> 24) >= len(pl.masters) or sig not in FORM_TYPE:
                    continue
                plug, local = ref(r.form_id, pm)
                got = master_record(PLUGINS[plug], local)
                if got is None:
                    unsupported.append((key, sig, '%06X' % local, 'vanilla record missing'))
                    continue
                v, vm = got
                base = dict(group=gi, plugin=plug, form_type=FORM_TYPE[sig], local=local)
                if sig in LL_BASE:
                    lb = LL_BASE[sig]
                    for code, off in ((b'LVLD', 0x2A), (b'LVLF', 0x2B)):
                        a, b = v.find(code), r.find(code)
                        if a != b and b is not None and a is not None:
                            ops.append(dict(base, op=OP_SCALAR, offset=lb + off, size=1, expect=a[0], value=b[0]))
                    a, b = v.find(b'LVLG'), r.find(b'LVLG')
                    if a != b:
                        ea = ref(struct.unpack('<I', a)[0], vm) if a else (0xFF, 0)
                        eb = ref(struct.unpack('<I', b)[0], pm) if b else (0xFF, 0)
                        ops.append(dict(base, op=OP_FORMPTR, offset=lb + 0x08, size=8, expect_plugin=ea[0], expect=ea[1], value_plugin=eb[0], value=eb[1]))
                    removed, added = diff_pairs(lvlo(v, vm), lvlo(r, pm))
                    for old in list(removed):
                        match = next((n for n in added if n[1] == old[1] and n[2] == old[2]), None)
                        if match:
                            added.remove(match)
                            removed.remove(old)
                            ops.append(dict(base, op=OP_LL_REPLACE, offset=lb, size=0, expect_plugin=old[0][0], expect=old[0][1], value_plugin=match[0][0], value=match[0][1], level=old[1], count=old[2]))
                    for old in removed:
                        ops.append(dict(base, op=OP_LL_REMOVE, offset=lb, size=0, expect_plugin=old[0][0], expect=old[0][1], value_plugin=0xFF, value=0, level=old[1], count=old[2]))
                    for new in added:
                        unsupported.append((key, sig, '%06X' % local, 'needs added entry %r' % (new,)))
                elif sig == 'OTFT':
                    removed, added = diff_pairs(formlist(v.find(b'INAM'), vm), formlist(r.find(b'INAM'), pm))
                    for old, new in zip(removed, added):
                        ops.append(dict(base, op=OP_ARR_REPLACE, offset=0x20, size=0, expect_plugin=old[0], expect=old[1], value_plugin=new[0], value=new[1]))
                    if len(removed) != len(added):
                        unsupported.append((key, sig, '%06X' % local, 'outfit size change'))
                elif sig == 'CONT':
                    removed, added = diff_pairs(cnto(v, vm), cnto(r, pm))
                    for old in list(removed):
                        match = next((n for n in added if n[1] == old[1]), None)
                        if match:
                            added.remove(match)
                            removed.remove(old)
                            ops.append(dict(base, op=OP_CONT_REPLACE, offset=0x68, size=0, expect_plugin=old[0][0], expect=old[0][1], value_plugin=match[0][0], value=match[0][1], count=old[1]))
                    for new in added:
                        ops.append(dict(base, op=OP_CONT_APPEND, offset=0x68, size=0, expect_plugin=0xFF, expect=0, value_plugin=new[0][0], value=new[0][1], count=new[1]))
                    if removed:
                        unsupported.append((key, sig, '%06X' % local, 'container needs %d removed entries' % len(removed)))
                elif sig == 'WEAP':
                    a, b = v.find(b'DNAM'), r.find(b'DNAM')
                    if a[12:16] != b[12:16]:
                        ops.append(dict(base, op=OP_SCALAR, offset=0x198 + 0xCC, size=4, expect=struct.unpack_from('<I', a, 12)[0], value=struct.unpack_from('<I', b, 12)[0]))
                    fa, fb = struct.unpack_from('<I', a, 48)[0], struct.unpack_from('<I', b, 48)[0]
                    if fa != fb:
                        mask = fa ^ fb
                        ops.append(dict(base, op=OP_FLAGS, offset=0x198 + 0x110, size=4, expect=fa & mask, value=fb & mask, count=mask))
                elif sig == 'IPCT':
                    a, b = v.find(b'DNAM'), r.find(b'DNAM')
                    if a != b:
                        ea, eb = ref(struct.unpack('<I', a)[0], vm), ref(struct.unpack('<I', b)[0], pm)
                        ops.append(dict(base, op=OP_FORMPTR, offset=0x68, size=8, expect_plugin=ea[0], expect=ea[1], value_plugin=eb[0], value=eb[1]))
                elif sig == 'NPC_':
                    a, b = v.find(b'ACBS'), r.find(b'ACBS')
                    for off, mem, size, kind in ((0, 0x70, 4, 'flags'), (6, 0x76, 2, 'scalar'), (14, 0x7E, 2, 'flags')):
                        fa = int.from_bytes(a[off:off + size], 'little')
                        fb = int.from_bytes(b[off:off + size], 'little')
                        if fa == fb:
                            continue
                        if kind == 'flags':
                            mask = fa ^ fb
                            ops.append(dict(base, op=OP_FLAGS, offset=mem, size=size, expect=fa & mask, value=fb & mask, count=mask))
                        else:
                            ops.append(dict(base, op=OP_SCALAR, offset=mem, size=size, expect=fa, value=fb))
                elif sig == 'GLOB':
                    a, b = v.find(b'FLTV'), r.find(b'FLTV')
                    if a != b:
                        ops.append(dict(base, op=OP_SCALAR, offset=0x30, size=4, expect=struct.unpack('<I', a)[0], value=struct.unpack('<I', b)[0]))
                elif sig == 'ARMO':
                    a, b = v.find(b'BOD2'), r.find(b'BOD2')
                    if a[:4] != b[:4]:
                        ops.append(dict(base, op=OP_SCALAR, offset=0x1E8, size=4, expect=struct.unpack_from('<I', a)[0], value=struct.unpack_from('<I', b)[0]))
                elif sig == 'MATT':
                    a, b = v.find(b'BNAM'), r.find(b'BNAM')
                    if a != b and a is not None and b is not None:
                        ops.append(dict(base, op=OP_SCALAR, offset=0x78, size=4, expect=struct.unpack('<I', a)[0], value=struct.unpack('<I', b)[0]))
                elif sig == 'PERK':
                    a, b = v.find(b'DATA'), r.find(b'DATA')
                    if a and b and len(a) >= 5 and len(b) >= 5 and a[3] != b[3]:
                        ops.append(dict(base, op=OP_SCALAR, offset=0x5B, size=1, expect=a[3], value=b[3]))
    return groups, ops, unsupported


def runtime_table():
    rows = []
    for rt, packed in RUNTIME_KEYS.items():
        slot = 2 if rt.startswith('1.11') else 1
        vals = {}
        for name, ids in IDS.items():
            off = addrlib.resolve(rt, ids[slot])
            if off is None:
                raise SystemExit('unresolved %s on %s' % (name, rt))
            vals[name] = off
        rows.append((rt, packed, vals['GetFormByNumericID'], vals['DataHandler']))
    return rows


def emit(groups, ops, runtimes):
    lines = ['#pragma once', '#include "abi.h"', '#include "rdb.h"', 'namespace CoyoteRecords {']
    lines.append('constexpr CoyoteRdb::Symbol getFormSymbol{%d,{%d,0}};' % (IDS['GetFormByNumericID'][0], IDS['GetFormByNumericID'][1]))
    lines.append('constexpr CoyoteRdb::Symbol dataHandlerSymbol{%d,{%d,%d}};' % (IDS['DataHandler'][0], IDS['DataHandler'][2], IDS['DataHandler'][1]))
    lines.append('constexpr CoyoteRdb::Symbol memorySingletonSymbol{%d,{%d,%d}};' % (IDS['MemorySingleton'][0], IDS['MemorySingleton'][2], IDS['MemorySingleton'][1]))
    lines.append('constexpr CoyoteRdb::Symbol memoryAllocateSymbol{%d,{%d,0}};' % (IDS['MemoryAllocate'][0], IDS['MemoryAllocate'][1]))
    lines.append('constexpr const char* plugins[] = {' + ','.join('"%s"' % p for p in PLUGINS) + '};')
    lines.append('struct Group { const wchar_t* key; int defaultOn; };')
    lines.append('constexpr Group groups[] = {' + ','.join('{L"%s",%d}' % (g['key'], g['default']) for g in groups) + '};')
    lines.append('struct Op { U16 group; U8 plugin; U8 formType; U32 local; U8 op; U8 size; U16 offset; U64 expect; U64 value; U8 expectPlugin; U8 valuePlugin; U16 level; S64 count; };')
    rows = []
    for o in ops:
        rows.append('{%d,%d,0x%02X,0x%06X,%d,%d,0x%X,0x%X,0x%X,%d,%d,%d,%d}' % (o['group'], o['plugin'], o['form_type'], o['local'], o['op'], o['size'], o['offset'], o['expect'], o['value'], o.get('expect_plugin', 0xFF), o.get('value_plugin', 0xFF), o.get('level', 0), o.get('count', 0)))
    lines.append('constexpr Op ops[] = {' + ',\n'.join(rows) + '};')
    lines.append('}')
    (NATIVE / 'minimal/record_fixes.h').write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    groups, ops, unsupported = build()
    runtimes = runtime_table()
    import bisect
    import rdb
    db = rdb.RuntimeDatabase()
    raw = (rdb.DEFAULT).read_bytes()
    count = struct.unpack_from('<Q', raw, 0)[0]
    legacy = struct.unpack_from('<%dQ' % (count * 2), raw, 8)
    for name, ids in IDS.items():
        k = bisect.bisect_left(legacy[0::2], ids[0])
        assert legacy[0::2][k] == ids[0] and legacy[1::2][k] == addrlib.resolve('1.10.163', ids[0]), name
        for rt in ('1.10.984', '1.11.221', '1.11.240'):
            ver = tuple(int(x) for x in rt.split('.')) + (0,)
            got = next((r for r, _ in (db.known_rva(i, ver) for i in (ids[2], ids[1])) if r is not None), None)
            assert got == addrlib.resolve(rt, ids[2 if rt.startswith('1.11') else 1]), (name, rt, got)
    print('runtime database matches address library on 1.10.163, 1.10.984, 1.11.221, 1.11.240')
    assertion_groups = []
    for gi, g in enumerate(groups):
        aops = []
        for o in ops:
            if o['group'] != gi:
                continue
            if o['op'] == OP_FORMPTR and o['form_type'] == FORM_TYPE['IPCT'] and o['offset'] == 0x68:
                aops.append({'form_type': 'IPCT', 'subrecord': 'DNAM', 'esp_offset': 0, 'width': 8, 'runtime_offset': 0x68})
            if o['op'] == OP_SCALAR and o['form_type'] == FORM_TYPE['PERK'] and o['offset'] == 0x5B and o['size'] == 1:
                aops.append({'form_type': 'PERK', 'subrecord': 'DATA', 'esp_offset': 3, 'width': 1, 'runtime_offset': 0x5B})
        if aops:
            assertion_groups.append({'name': g['key'], 'ops': aops})
    assert_fix_layouts(assertion_groups, NATIVE.parent / 'build' / 'xedit-subrecord-layouts.json', {'IPCT': 0xC0, 'PERK': 0x98})
    emit(groups, ops, runtimes)
    (NATIVE / 'build/record-fixes-plan.json').parent.mkdir(exist_ok=True)
    (NATIVE / 'build/record-fixes-plan.json').write_text(json.dumps({'groups': groups, 'ops': ops, 'unsupported': unsupported, 'runtimes': [(r, hex(p), hex(g), hex(d)) for r, p, g, d in runtimes]}, indent=1))
    print(len(ops), 'ops;', Counter(o['op'] for o in ops), 'unsupported:', unsupported)
    for r in runtimes:
        print(r[0], hex(r[2]), hex(r[3]))
