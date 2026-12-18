import struct
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import lightplan


def record(signature: bytes, form_id: int, payload: bytes = b"") -> bytes:
    return signature + struct.pack("<I", len(payload)) + struct.pack("<I", 0) + struct.pack("<I", form_id) + bytes(8) + payload


def tes4(masters, flags=0) -> bytes:
    body = b""
    for master in masters:
        name = master.encode("ascii") + b"\0"
        body += b"MAST" + struct.pack("<H", len(name)) + name
    body += b"DATA" + struct.pack("<H", 8) + bytes(8)
    return b"TES4" + struct.pack("<I", len(body)) + struct.pack("<I", flags) + bytes(4) + bytes(8) + body


def group(label: bytes, contents: bytes) -> bytes:
    header = b"GRUP" + struct.pack("<I", len(contents) + 24) + label + struct.pack("<I", 0) + bytes(4) + struct.pack("<I", len(contents))
    return header + contents


def plugin(path: Path, masters, records, flags=0) -> Path:
    body = tes4(masters, flags)
    for form_id, signature, payload in records:
        body += record(signature, form_id, payload)
    path.write_bytes(body)
    return path


def main() -> int:
    cases = []
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)

        small = plugin(root / "small.esp", ["Fallout4.esm"], [(0x01000800 + i, b"WEAP", bytes(4)) for i in range(10)])
        cases.append(("small plugin is eligible", lightplan.scan(small), True, None))

        many = plugin(root / "many.esp", ["Fallout4.esm"], [(0x01000000 + i, b"WEAP", b"") for i in range(0x1000)])
        cases.append(("record overflow is rejected", lightplan.scan(many), False, "new records"))

        high = plugin(root / "high.esp", ["Fallout4.esm"], [(0x01123456, b"WEAP", b"")])
        cases.append(("local ID overflow is rejected", lightplan.scan(high), False, "0xFFF"))

        cell = plugin(root / "cell.esp", ["Fallout4.esm"], [(0x01000A00, b"CELL", bytes(4))])
        cases.append(("new CELL is rejected", lightplan.scan(cell), False, "CELL"))

        light = plugin(root / "light.esp", ["Fallout4.esm"], [(0x01000800, b"WEAP", b"")], flags=0x200)
        cases.append(("light flagged plugin is skipped", lightplan.scan(light), False, "already"))

        esm = plugin(root / "master.esm", ["Fallout4.esm"], [(0x01000800, b"WEAP", b"")], flags=0x1)
        cases.append(("master file is skipped", lightplan.scan(esm), False, "master"))

        overrides = plugin(root / "overrides.esp", ["Fallout4.esm"], [(0x00012345, b"WEAP", b""), (0x00012346, b"ARMO", b"")])
        cases.append(("override-only plugin is eligible", lightplan.scan(overrides), True, None))

        two = plugin(root / "two.esp", ["Fallout4.esm", "DLCRobot.esm"], [(0x02000800, b"WEAP", b"")])
        cases.append(("self index follows master count", lightplan.scan(two), True, None))

        nested = root / "nested.esp"
        inner = record(b"WEAP", 0x01000801, b"")
        nested.write_bytes(tes4(["Fallout4.esm"]) + group(b"WEAP", group(b"WEAP", inner)))
        cases.append(("grouped records are counted", lightplan.scan(nested), True, None))

        junk = root / "junk.esp"
        junk.write_bytes(b"NOPE" + bytes(40))
        cases.append(("non plugin is rejected", lightplan.scan(junk), False, "not a TES4"))

        empty = plugin(root / "empty.esp", ["Fallout4.esm"], [])
        cases.append(("plugin without records is eligible", lightplan.scan(empty), True, None))

    failures = []
    for label, result, eligible, reason in cases:
        ok = result["eligible"] is eligible and (reason is None or reason in result["reason"])
        if not ok:
            failures.append("%s -> eligible=%s reason=%s" % (label, result["eligible"], result["reason"]))
        print("%-38s %s  %s" % (label, "pass" if ok else "FAIL", result["reason"]))

    print()
    if failures:
        print("failures: %d" % len(failures))
        for failure in failures:
            print("  " + failure)
        return 1
    print("cases: %d all passed" % len(cases))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
