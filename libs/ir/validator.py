from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import jsonschema


def load_schema(schema_path: Path) -> dict[str, Any]:
    return json.loads(schema_path.read_text(encoding="utf-8"))


def validate_payload(payload: Any, schema_path: Path) -> None:
    schema = load_schema(schema_path)
    jsonschema.validate(instance=payload, schema=schema)


def validate_json_file(json_file: Path, schema_path: Path) -> None:
    payload = json.loads(json_file.read_text(encoding="utf-8"))
    validate_payload(payload, schema_path)
