from __future__ import annotations

import argparse
import os
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lightplan

FULL_SLOTS = 254


def read_order(path: Path) -> list[str]:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    starred = any(line.strip().startswith("*") for line in lines)
    order = []
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("*"):
            line = line[1:].strip()
        elif starred:
            continue
        if line:
            order.append(line)
    return order


def index_files(root: Path, wanted: set[str]) -> dict[str, list[Path]]:
    found: dict[str, list[Path]] = {}
    bases = [root / "mods", root / "overwrite", root, root / "data"]
    for base in bases:
        if not base.is_dir():
            continue
        for cur, dirs, files in os.walk(base):
            if str(cur)[len(str(base)):].count(os.sep) > 2:
                dirs[:] = []
                continue
            for name in files:
                key = name.lower()
                if key in wanted:
                    found.setdefault(key, []).append(Path(cur) / name)
    return found


def header_flags(path: Path) -> int | None:
    try:
        with path.open("rb") as handle:
            head = handle.read(24)
    except OSError:
        return None
    if len(head) < 24 or head[0:4] != b"TES4":
        return None
    return struct.unpack_from("<I", head, 8)[0]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Audit a load order against the 254 full-plugin ceiling")
    parser.add_argument("--root", required=True, help="MO2 instance root")
    parser.add_argument("--plugins", required=True, help="plugins.txt for the profile")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    root = Path(args.root)
    order = read_order(Path(args.plugins))
    found = index_files(root, {n.lower() for n in order})

    full: list[tuple[int, str, Path, int]] = []
    light = 0
    missing: list[str] = []
    for position, name in enumerate(order):
        entry = None
        for candidate in found.get(name.lower(), []):
            flags = header_flags(candidate)
            if flags is not None:
                entry = (candidate, flags)
                break
        if entry is None:
            missing.append(name)
            continue
        path, flags = entry
        if flags & 0x200:
            light += 1
        else:
            full.append((position, name, path, flags))

    promote: list[dict] = []
    compact: list[dict] = []
    blocked: list[dict] = []
    for position, name, path, flags in full:
        scan = lightplan.scan(path)
        record = {
            "name": name,
            "position": position,
            "records": scan["new_records"],
            "max_local_id": scan["max_local_id"],
        }
        if flags & 1:
            record["reason"] = "master file"
            blocked.append(record)
            continue
        record["reason"] = scan["reason"]
        if scan["eligible"]:
            promote.append(record)
            continue
        spare = 0x800 - (scan["ids_in_range"] or 0)
        fixable = (
            not scan["new_cell"]
            and (scan["new_records"] or 0) <= 0xFFE
            and (scan["masters"] or 0) <= 0xFD
            and (scan["ids_above_range"] or 0) <= spare
        )
        record["spare_ids"] = spare
        record["ids_above_range"] = scan["ids_above_range"]
        (compact if fixable else blocked).append(record)

    overflow = max(0, len(full) - FULL_SLOTS)
    report = {
        "active": len(order),
        "light": light,
        "full": len(full),
        "full_slots": FULL_SLOTS,
        "overflow": overflow,
        "promotable": len(promote),
        "compactable": len(compact),
        "blocked": len(blocked),
        "shortfall_after_promotion": max(0, overflow - len(promote)),
        "shortfall_after_both": max(0, overflow - len(promote) - len(compact)),
        "missing": missing,
        "promote": promote,
        "compact": compact,
        "blocked_plugins": blocked,
    }

    if args.json:
        import json
        print(json.dumps(report, indent=2))
        return 0

    print("active plugins        : %d" % report["active"])
    print("light flagged         : %d" % report["light"])
    print("full flagged          : %d" % report["full"])
    print("full slots            : %d" % FULL_SLOTS)
    print("over the ceiling      : %d" % report["overflow"])
    print("promotable now        : %d" % report["promotable"])
    print("fixable by compaction : %d" % report["compactable"])
    print("permanently ineligible: %d" % report["blocked"])
    print("short after promotion : %d" % report["shortfall_after_promotion"])
    print("short after both      : %d" % report["shortfall_after_both"])
    if missing:
        print("unresolved files      : %d" % len(missing))
    print()
    counts: dict[str, int] = {}
    for item in blocked:
        key = item["reason"].split(" over ")[0].split(" 0x")[0]
        counts[key] = counts.get(key, 0) + 1
    print("why plugins stay full:")
    for key, value in sorted(counts.items(), key=lambda kv: -kv[1]):
        print("  %-34s %4d" % (key, value))
    if promote:
        print()
        print("promotable now:")
        for item in promote:
            print("  %-55s records=%-5s max_local=0x%X" % (item["name"], item["records"], item["max_local_id"]))
    if compact:
        print()
        print("fixable by FormID compaction:")
        for item in compact:
            print("  %-55s remap=%-5s spare=%-5s max_local=0x%X" % (
                item["name"], item["ids_above_range"], item["spare_ids"], item["max_local_id"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
