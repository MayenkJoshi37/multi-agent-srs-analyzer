import json
from pathlib import Path
import sys

import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from tools.document_parser import parse_file, parse_multiple_files
from tools.json_validator import validate_against_schema, validate_json

SCHEMAS_DIR = ROOT_DIR / "schemas"
SAMPLE_DOC = ROOT_DIR / "sample_docs" / "example_srs_brief.txt"


def test_validate_json_strips_markdown_fences():
    raw = '```json\n{"ok": true, "items": [1, 2]}\n```'
    ok, parsed = validate_json(raw)
    assert ok is True
    assert parsed == {"ok": True, "items": [1, 2]}


def test_validate_json_extracts_embedded_object():
    raw = 'Here is the result:\n{"functional_requirements": []}\nDone.'
    ok, parsed = validate_json(raw)
    assert ok is True
    assert parsed == {"functional_requirements": []}


def test_validate_json_rejects_invalid_input():
    ok, err = validate_json("not valid json at all")
    assert ok is False
    assert isinstance(err, str)


def test_schema_files_are_valid_json():
    schema_files = list(SCHEMAS_DIR.glob("*.json"))
    assert len(schema_files) >= 4
    for path in schema_files:
        data = json.loads(path.read_text(encoding="utf-8"))
        assert isinstance(data, dict)
        assert "type" in data or "$schema" in data or "properties" in data


def test_validate_against_schema_reports_invalid_and_accepts_valid():
    extractor_schema = SCHEMAS_DIR / "extractor_schema.json"
    ok, errors = validate_against_schema({"functional_requirements": [{}]}, str(extractor_schema))
    assert ok is False
    assert len(errors) > 0

    ok_valid, valid_errors = validate_against_schema(
        {"actors": ["User"], "functional_requirements": [{"id": "FR-1", "description": "Sign in"}]},
        str(extractor_schema),
    )
    assert ok_valid is True
    assert valid_errors == []


def test_parse_sample_srs_document_and_reject_unknown_ext(tmp_path):
    content = parse_file(str(SAMPLE_DOC))
    assert len(content.strip()) > 20
    combined = parse_multiple_files([str(SAMPLE_DOC)])
    assert content.strip() in combined

    bad = tmp_path / "notes.csv"
    bad.write_text("a,b", encoding="utf-8")
    with pytest.raises(ValueError):
        parse_file(str(bad))
