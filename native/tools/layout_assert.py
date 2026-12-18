import json
from pathlib import Path


class LayoutAssertionError(RuntimeError):
    pass


def load_xedit_layouts(json_path: Path) -> dict:
    if not json_path.exists():
        raise LayoutAssertionError(f"Missing layout manifest: {json_path}")
    return json.loads(json_path.read_text(encoding="utf-8"))


def find_subrecord(record_def: dict, subrecord_sig: str) -> dict | None:
    target = subrecord_sig.upper()
    for sub in record_def.get("subrecords", []):
        sig = sub.get("signature")
        name = sub.get("name")
        if isinstance(sig, str) and sig.upper() == target:
            return sub
        if isinstance(name, str) and name.upper() == target:
            return sub
    return None


def resolve_field_in_subrecord(subrecord_def: dict, field_name: str) -> dict | None:
    detail = subrecord_def.get("detail", {})
    if detail.get("kind") == "struct":
        for field in detail.get("fields", []):
            if field.get("name", "").lower() == field_name.lower():
                return field
    elif detail.get("name", "").lower() == field_name.lower():
        merged = dict(detail)
        merged["offset"] = 0
        return merged
    return None


def assert_fix_layouts(
    plan_groups: list[dict],
    layouts_path: Path,
    runtime_bounds: dict[str, int] | None = None,
) -> None:
    layouts = load_xedit_layouts(layouts_path)
    bounds = runtime_bounds or {}

    for group in plan_groups:
        group_name = group.get("name", "<unnamed>")
        for op in group.get("ops", []):
            form_type = op.get("form_type", "").upper()
            sub_sig = op.get("subrecord", "").upper()
            field_name = op.get("xedit_field", "")
            esp_offset = op.get("esp_offset")
            byte_width = op.get("width")
            runtime_offset = op.get("runtime_offset")

            if form_type and form_type in layouts:
                rec_def = layouts[form_type]
                if sub_sig:
                    sub_def = find_subrecord(rec_def, sub_sig)
                    if sub_def is None:
                        raise LayoutAssertionError(
                            f"[{group_name}] Subrecord {sub_sig} not found in {form_type}"
                        )
                    sub_size = sub_def.get("size")
                    if isinstance(sub_size, int) and isinstance(esp_offset, int) and isinstance(byte_width, int):
                        if esp_offset < 0 or (esp_offset + byte_width) > sub_size:
                            raise LayoutAssertionError(
                                f"[{group_name}] {form_type}.{sub_sig} write [{esp_offset}:{esp_offset + byte_width}] exceeds subrecord size {sub_size}"
                            )
                    if field_name:
                        field_def = resolve_field_in_subrecord(sub_def, field_name)
                        if field_def is None:
                            raise LayoutAssertionError(
                                f"[{group_name}] Field '{field_name}' missing in {form_type}.{sub_sig}"
                            )
                        expected_off = field_def.get("offset")
                        expected_sz = field_def.get("size")
                        if isinstance(expected_off, int) and isinstance(esp_offset, int) and expected_off != esp_offset:
                            raise LayoutAssertionError(
                                f"[{group_name}] {form_type}.{sub_sig}.{field_name} offset drift: plan={esp_offset}, xedit={expected_off}"
                            )
                        if isinstance(expected_sz, int) and isinstance(byte_width, int) and expected_sz != byte_width:
                            raise LayoutAssertionError(
                                f"[{group_name}] {form_type}.{sub_sig}.{field_name} width drift: plan={byte_width}, xedit={expected_sz}"
                            )

            if form_type in bounds and isinstance(runtime_offset, int) and isinstance(byte_width, int):
                max_class_size = bounds[form_type]
                if runtime_offset < 0 or (runtime_offset + byte_width) > max_class_size:
                    raise LayoutAssertionError(
                        f"[{group_name}] {form_type} runtime write [{runtime_offset}:{runtime_offset + byte_width}] exceeds class size {max_class_size:#x}"
                    )
