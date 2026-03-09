from __future__ import annotations

from pathlib import Path

from libs.config.settings import Settings


def raw_root(settings: Settings) -> Path:
    return settings.data_root / "raw"


def processed_root(settings: Settings) -> Path:
    return settings.output_root


def benchmark_root(settings: Settings) -> Path:
    return settings.data_root / "benchmark"


def annotations_root(settings: Settings) -> Path:
    return settings.data_root / "annotations"


def raw_case_dir(settings: Settings, case_id: str) -> Path:
    return raw_root(settings) / case_id


def processed_case_dir(settings: Settings, case_id: str) -> Path:
    return processed_root(settings) / case_id


def preprocessing_dir(settings: Settings, case_id: str) -> Path:
    return processed_case_dir(settings, case_id) / "preprocessing"


def geometry_dir(settings: Settings, case_id: str) -> Path:
    return processed_case_dir(settings, case_id) / "geometry"


def previews_dir(settings: Settings, case_id: str) -> Path:
    return processed_case_dir(settings, case_id) / "previews"


def exports_dir(settings: Settings, case_id: str) -> Path:
    return processed_case_dir(settings, case_id) / "exports"


def benchmark_file(settings: Settings) -> Path:
    return benchmark_root(settings) / "m0_m1_minimal_cases.json"
