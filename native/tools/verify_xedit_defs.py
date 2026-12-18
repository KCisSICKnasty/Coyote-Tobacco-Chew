import argparse
import json
import re
from pathlib import Path

TYPE_SIZES = {
    "itU8": 1,
    "itS8": 1,
    "itU16": 2,
    "itS16": 2,
    "itU32": 4,
    "itS32": 4,
    "itU64": 8,
    "itS64": 8,
}

DEFAULT_SIGNATURES = [
    "NPC_",
    "WEAP",
    "IPCT",
    "PERK",
    "MGEF",
    "ENCH",
    "IDLE",
    "BOOK",
    "MUST",
    "ARMO",
    "CONT",
    "LVLI",
    "GLOB",
    "MATT",
]


def find_definitions_file(xedit_root: Path) -> Path:
    matches = list(xedit_root.rglob("wbDefinitionsFO4.pas"))
    if not matches:
        raise FileNotFoundError(f"wbDefinitionsFO4.pas not found under {xedit_root}")
    return matches[0]


def split_top_level_args(text: str) -> list[str]:
    args = []
    current = []
    paren_depth = 0
    bracket_depth = 0
    in_string = False
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == "'":
            if in_string and i + 1 < len(text) and text[i + 1] == "'":
                current.append("''")
                i += 2
                continue
            in_string = not in_string
            current.append(ch)
        elif not in_string:
            if ch == "(":
                paren_depth += 1
                current.append(ch)
            elif ch == ")":
                paren_depth -= 1
                current.append(ch)
            elif ch == "[":
                bracket_depth += 1
                current.append(ch)
            elif ch == "]":
                bracket_depth -= 1
                current.append(ch)
            elif ch == "," and paren_depth == 0 and bracket_depth == 0:
                args.append("".join(current).strip())
                current = []
            else:
                current.append(ch)
        else:
            current.append(ch)
        i += 1
    if current:
        args.append("".join(current).strip())
    return args


def extract_call_body(source: str, start_idx: int) -> tuple[str, int]:
    paren_depth = 0
    in_string = False
    i = start_idx
    body_start = -1
    while i < len(source):
        ch = source[i]
        if ch == "'":
            if in_string and i + 1 < len(source) and source[i + 1] == "'":
                i += 2
                continue
            in_string = not in_string
        elif not in_string:
            if ch == "(":
                if paren_depth == 0:
                    body_start = i + 1
                paren_depth += 1
            elif ch == ")":
                paren_depth -= 1
                if paren_depth == 0:
                    return source[body_start:i], i + 1
        i += 1
    return "", len(source)


def unquote_pas(token: str) -> str:
    token = token.strip()
    if token.startswith("'") and token.endswith("'") and len(token) >= 2:
        return token[1:-1].replace("''", "'")
    return token


def evaluate_field(expr: str) -> dict:
    expr = expr.strip()
    m = re.match(r"^(\w+)\s*\(", expr)
    if not m:
        return {"kind": "unknown", "raw": expr, "size": None}

    fn = m.group(1)
    body, _ = extract_call_body(expr, m.end() - 1)
    args = split_top_level_args(body)

    if fn == "wbSubRecord":
        sig = unquote_pas(args[0]) if len(args) > 0 else ""
        name = unquote_pas(args[1]) if len(args) > 1 else ""
        inner = evaluate_field(args[2]) if len(args) > 2 else {"size": None}
        return {
            "kind": "subrecord",
            "signature": sig,
            "name": name,
            "size": inner.get("size"),
            "detail": inner,
        }

    if fn in ("wbStruct", "wbStructSK"):
        struct_name = unquote_pas(args[0]) if fn == "wbStruct" and args else unquote_pas(args[1]) if len(args) > 1 else ""
        array_arg = next((a for a in args if a.strip().startswith("[")), None)
        fields = []
        offset = 0
        fixed = True
        if array_arg:
            inner_list = array_arg.strip()[1:-1]
            elements = split_top_level_args(inner_list)
            for el in elements:
                parsed = evaluate_field(el)
                parsed["offset"] = offset if fixed else None
                fields.append(parsed)
                sz = parsed.get("size")
                if isinstance(sz, int):
                    offset += sz
                else:
                    fixed = False
        return {
            "kind": "struct",
            "name": struct_name,
            "size": offset if fixed else None,
            "fields": fields,
        }

    if fn == "wbInteger":
        name = unquote_pas(args[0]) if args else ""
        itype = args[1].strip() if len(args) > 1 else ""
        size = TYPE_SIZES.get(itype)
        return {"kind": "integer", "name": name, "int_type": itype, "size": size}

    if fn == "wbFloat":
        name = unquote_pas(args[0]) if args else ""
        return {"kind": "float", "name": name, "size": 4}

    if fn == "wbFormID":
        name = unquote_pas(args[0]) if args else ""
        return {"kind": "formid", "name": name, "size": 4}

    if fn == "wbByteArray":
        name = unquote_pas(args[0]) if args else ""
        size = None
        if len(args) > 1 and args[1].strip().isdigit():
            size = int(args[1].strip())
        return {"kind": "bytes", "name": name, "size": size}

    if fn == "wbFlags":
        flags_arg = args[0].strip() if args else "[]"
        count = len(split_top_level_args(flags_arg[1:-1])) if flags_arg.startswith("[") else 0
        size = 1 if count <= 8 else 2 if count <= 16 else 4 if count <= 32 else 8
        return {"kind": "flags", "flag_count": count, "size": size}

    if fn in ("wbString", "wbStringForward", "wbLString"):
        name = unquote_pas(args[0]) if args else ""
        size = int(args[1].strip()) if len(args) > 1 and args[1].strip().isdigit() else None
        return {"kind": "string", "name": name, "size": size}

    if fn in ("wbArray", "wbArrayS"):
        name = unquote_pas(args[0]) if args else ""
        elem = evaluate_field(args[1]) if len(args) > 1 else {"size": None}
        count = int(args[2].strip()) if len(args) > 2 and args[2].strip().isdigit() else None
        total = elem["size"] * count if isinstance(elem.get("size"), int) and count is not None else None
        return {"kind": "array", "name": name, "count": count, "element": elem, "size": total}

    return {"kind": fn, "name": unquote_pas(args[0]) if args else "", "size": None}


def parse_record_blocks(pas_text: str, target_sigs: set[str]) -> dict:
    results = {}
    patterns = [
        (re.compile(r"wbRecord\s*\(\s*([A-Z0-9_]{4})\s*,"), "wbRecord"),
        (re.compile(r"RegisterRecordDef\s*\(\s*([A-Z0-9_]{4})\s*,"), "RegisterRecordDef"),
    ]
    for pattern, fn_name in patterns:
        for match in pattern.finditer(pas_text):
            sig = match.group(1)
            if sig not in target_sigs or sig in results:
                continue
            body, _ = extract_call_body(pas_text, match.start() + len(fn_name))
            args = split_top_level_args(body)
            record_name = unquote_pas(args[1]) if len(args) > 1 else sig
            subrecords = []
            array_arg = next((a for a in reversed(args) if a.strip().startswith("[")), None)
            if array_arg:
                items = split_top_level_args(array_arg.strip()[1:-1])
                for item in items:
                    parsed = evaluate_field(item)
                    subrecords.append(parsed)
            results[sig] = {
                "signature": sig,
                "name": record_name,
                "subrecords": subrecords,
            }
    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--xedit-dir",
        type=Path,
        default=Path(r"F:\Claude\Sources\Reference\TES5Edit"),
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(r"D:\Claude\coyote tobacco chew\build\xedit-subrecord-layouts.json"),
    )
    parser.add_argument(
        "--sigs",
        nargs="*",
        default=DEFAULT_SIGNATURES,
    )
    args = parser.parse_args()

    pas_path = find_definitions_file(args.xedit_dir)
    pas_text = pas_path.read_text(encoding="utf-8", errors="replace")
    target_sigs = {s.upper() for s in args.sigs}
    parsed = parse_record_blocks(pas_text, target_sigs)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(parsed, indent=2), encoding="utf-8")
    print(f"Parsed {len(parsed)} record definitions from {pas_path} -> {args.out}")


if __name__ == "__main__":
    main()
