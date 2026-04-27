import json
from typing import Any

from jsonschema import Draft7Validator


def _strip_code_fences(text: str) -> str:
    s = (text or "").strip()
    if s.startswith("```"):
        # Drop the first fence line and the trailing fence if present.
        lines = s.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        s = "\n".join(lines).strip()
    return s


def _extract_json_candidate(text: str) -> str | None:
    s = _strip_code_fences(text)
    if not s:
        return None

    # If it already looks like JSON, return as-is.
    if s[0] in "{[":
        return s

    # Otherwise, try to pull the first {...} or [...] block.
    obj_start = s.find("{")
    obj_end = s.rfind("}")
    if obj_start != -1 and obj_end != -1 and obj_end > obj_start:
        return s[obj_start : obj_end + 1].strip()

    arr_start = s.find("[")
    arr_end = s.rfind("]")
    if arr_start != -1 and arr_end != -1 and arr_end > arr_start:
        return s[arr_start : arr_end + 1].strip()

    return None


def validate_json(json_string: str):
    try:
        candidate = _extract_json_candidate(json_string) or (json_string or "").strip()
        parsed = json.loads(candidate)
        return True, parsed
    except json.JSONDecodeError as e:
        return False, str(e)


def validate_against_schema(data: Any, schema_path: str):
    with open(schema_path, "r", encoding="utf-8") as f:
        schema = json.load(f)

    validator = Draft7Validator(schema)
    errors = sorted(validator.iter_errors(data), key=lambda e: e.path)

    if not errors:
        return True, []

    formatted = []
    for err in errors[:25]:
        path = ".".join([str(p) for p in err.path]) if err.path else "(root)"
        formatted.append(f"{path}: {err.message}")

    return False, formatted


def save_json(data: dict, filepath: str):
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


def load_json(filepath: str):
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)