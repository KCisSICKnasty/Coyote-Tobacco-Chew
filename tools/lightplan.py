from __future__ import annotations
import argparse
import json
import struct
import sys
from pathlib import Path

MAX_NEW_RECORDS = 0xFFE
MAX_LOCAL_ID = 0xFFF
LIGHT_FLAG = 0x200
MASTER_FLAG = 0x1
COMPRESSED_FLAG = 0x00040000


class PluginError(Exception):
    pass


def _u16(buffer: bytes, offset: int) -> int:
    return struct.unpack_from("<H", buffer, offset)[0]


def _u32(buffer: bytes, offset: int) -> int:
    return struct.unpack_from("<I", buffer, offset)[0]


def _head(buffer: bytes, offset: int) -> tuple[bytes, int, int, int]:
    if offset + 24 > len(buffer):
        raise PluginError("truncated record header")
    signature = buffer[offset:offset + 4]
    data_size = _u32(buffer, offset + 4)
    flags = _u32(buffer, offset + 8)
    form_id = _u32(buffer, offset + 12)
    return signature, data_size, flags, form_id


def masters_of(buffer: bytes, tes4_size: int) -> int:
    count = 0
    offset = 24
    end = 24 + tes4_size
    if end > len(buffer):
        raise PluginError("TES4 record extends past end of file")
    while offset + 6 <= end:
        size = _u16(buffer, offset + 4)
        if buffer[offset:offset + 4] == b"MAST":
            count += 1
        offset += 6 + size
        if size > end:
            raise PluginError("malformed subrecord")
    return count


def scan(path: Path, allow_masters: bool = False) -> dict:
    data = path.read_bytes()
    result = {
        "name": path.name,
        "bytes": len(data),
        "masters": None,
        "new_records": None,
        "max_local_id": None,
        "new_cell": False,
        "ids_above_range": None,
        "ids_in_range": None,
        "esm": False,
        "light": False,
        "eligible": False,
        "reason": "",
    }
    if len(data) < 24 or data[0:4] != b"TES4":
        result["reason"] = "not a TES4 plugin"
        return result
    _, tes4_size, header_flags, _ = _head(data, 0)
    result["esm"] = bool(header_flags & MASTER_FLAG)
    result["light"] = bool(header_flags & LIGHT_FLAG)
    try:
        masters = masters_of(data, tes4_size)
    except PluginError as error:
        result["reason"] = str(error)
        return result
    result["masters"] = masters
    if masters > 0xFD:
        result["reason"] = "more than 253 masters"
        return result
    new_records = 0
    max_local = 0
    new_cell = False
    above_range = 0
    inside_range = 0
    offset = 24 + tes4_size
    while offset + 24 <= len(data):
        signature, size, flags, form_id = _head(data, offset)
        if signature == b"GRUP":
            offset += 24
            continue
        if any(signature[i] < 0x20 or signature[i] > 0x7E for i in range(4)):
            result["reason"] = "unknown record signature at 0x%x" % offset
            return result
        if size > len(data):
            result["reason"] = "record size past end of file"
            return result
        if (form_id >> 24) == masters:
            new_records += 1
            local = form_id & 0xFFFFFF
            if local > max_local:
                max_local = local
            if local > 0xFFF:
                above_range += 1
            if 0x800 <= local <= 0xFFF:
                inside_range += 1
            if signature == b"CELL":
                new_cell = True
        offset += 24 + size
    result["new_records"] = new_records
    result["max_local_id"] = max_local
    result["new_cell"] = new_cell
    result["ids_above_range"] = above_range
    result["ids_in_range"] = inside_range
    if result["light"]:
        result["reason"] = "already flagged light"
    elif result["esm"] and not allow_masters:
        result["reason"] = "master file"
    elif new_cell:
        result["reason"] = "adds CELL records"
    elif new_records > MAX_NEW_RECORDS:
        result["reason"] = "%d new records over %d" % (new_records, MAX_NEW_RECORDS)
    elif max_local > MAX_LOCAL_ID:
        result["reason"] = "local ID 0x%X over 0xFFF" % max_local
    else:
        result["eligible"] = True
        result["reason"] = "ok"
    return result


def read_plugins_txt(path: Path) -> list[str]:
    names = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        name = line.strip()
        if not name or name.startswith("#"):
            continue
        if name.startswith("*"):
            name = name[1:]
        names.append(name)
    return names


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Build a Coyote light promotion plan")
    parser.add_argument("plugins", nargs="*", help="plugin files to inspect")
    parser.add_argument("--data", help="Data folder used to resolve plugins.txt entries")
    parser.add_argument("--plugins", dest="plugins_txt", help="plugins.txt to read")
    parser.add_argument("--out", help="write the plan file here")
    parser.add_argument("--max", type=int, default=64, help="maximum names in the plan")
    parser.add_argument("--light-used", type=int, default=0, help="light slots already in use")
    parser.add_argument("--allow-masters", action="store_true", help="permit .esm files")
    parser.add_argument("--json", action="store_true", help="machine readable report")
    args = parser.parse_args(argv)

    data_dir = Path(args.data) if args.data else None
    targets: list[Path] = [Path(p) for p in args.plugins]
    if args.plugins_txt:
        txt = Path(args.plugins_txt)
        base = data_dir if data_dir else txt.parent
        for name in read_plugins_txt(txt):
            for candidate in (base / name, base.parent / name):
                if candidate.exists():
                    targets.append(candidate)
                    break
    targets = [p for p in targets if p.exists() and p.suffix.lower() in (".esp", ".esm", ".esl")]
    if not targets:
        print("No plugins to inspect.", file=sys.stderr)
        return 2

    report = []
    plan = []
    light_slots = args.light_used
    for path in targets:
        entry = scan(path, args.allow_masters)
        report.append(entry)
        if entry["eligible"] and light_slots < 4090 and len(plan) < args.max:
            plan.append(entry["name"])
            light_slots += 1

    if args.json:
        print(json.dumps({"report": report, "plan": plan}, indent=2))
    else:
        width = max((len(e["name"]) for e in report), default=10)
        for entry in report:
            print("%-*s  %-8s  %s" % (width, entry["name"], "PROMOTE" if entry["eligible"] else "skip", entry["reason"]))
        print()
        print("plan: %d of %d inspected, %d light slots free" % (len(plan), len(report), 4090 - light_slots))

    if args.out:
        lines = ["# Coyote light promotion plan", "# one plugin file name per line, matched case-insensitively"]
        lines.extend(plan)
        Path(args.out).write_text("\n".join(lines) + "\n", encoding="ascii")
        print("wrote %s" % args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
