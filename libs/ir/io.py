from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: Any, overwrite: bool = True) -> None:
    if path.exists() and not overwrite:
        return
    ensure_parent(path)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_text(path: Path, text: str, overwrite: bool = True) -> None:
    if path.exists() and not overwrite:
        return
    ensure_parent(path)
    path.write_text(text, encoding="utf-8", newline="\n")
