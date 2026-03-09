from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _resolve_path(value: str | None, project_root: Path, default_relative: str) -> Path:
    raw = value or default_relative
    path = Path(raw)
    if path.is_absolute():
        return path
    return (project_root / path).resolve()


@dataclass(frozen=True)
class Settings:
    project_root: Path
    data_root: Path
    output_root: Path
    log_level: str
    bria_api_key: str | None

    @classmethod
    def from_env(cls, project_root: str | Path | None = None) -> "Settings":
        root = Path(project_root).resolve() if project_root else Path(__file__).resolve().parents[2]
        data_root = _resolve_path(os.getenv("DATA_ROOT"), root, "datasets")
        output_root = _resolve_path(os.getenv("OUTPUT_ROOT"), root, "datasets/processed")
        log_level = os.getenv("LOG_LEVEL", "INFO")
        bria_api_key = os.getenv("BRIA_API_KEY") or None
        return cls(
            project_root=root,
            data_root=data_root,
            output_root=output_root,
            log_level=log_level,
            bria_api_key=bria_api_key,
        )
