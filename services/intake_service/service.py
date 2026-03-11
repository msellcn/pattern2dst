from __future__ import annotations

from pathlib import Path
import re

from libs.exceptions.errors import InvalidInputError
from libs.ir.io import read_json
from libs.utils.paths import raw_case_dir


REQUIRED_BASE_ROLES = {"PANORAMA", "CORE_DETAIL"}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}
VIEW_PATTERNS = [
    ("PANORAMA", "view_panorama", re.compile(r"^full_(?!.*_rmbg\.).+", re.IGNORECASE)),
    ("CORE_DETAIL", "view_core", re.compile(r"^detail_(?!.*_rmbg\.).+", re.IGNORECASE)),
    ("HEM_DETAIL", "view_hem", re.compile(r"^hem_(?!.*_rmbg\.).+", re.IGNORECASE)),
]


def _matches_view_file(path: Path, prefix_pattern: re.Pattern[str]) -> bool:
    return path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS and bool(prefix_pattern.match(path.name))


def _auto_scan_views(case_dir: Path):
    views = []
    files = sorted(case_dir.iterdir(), key=lambda p: p.name.lower())

    for role, view_prefix, pattern in VIEW_PATTERNS:
        matched = [p for p in files if _matches_view_file(p, pattern)]
        for i, p in enumerate(matched, 1):
            views.append(
                {
                    "view_id": f"{view_prefix}_{i:02d}",
                    "role": role,
                    "filename": p.name,
                }
            )

    return views


def run(case_id: str, settings) -> dict:
    case_dir = raw_case_dir(settings, case_id)
    meta_path = case_dir / "case_meta.json"

    if not meta_path.exists():
        raise InvalidInputError(f"Missing case_meta.json for {case_id}")

    meta = read_json(meta_path)

    views = meta.get("views")
    if not views:
        views = _auto_scan_views(case_dir)
        meta["views"] = views

    roles = {view.get("role") for view in views}

    missing_roles = [role for role in REQUIRED_BASE_ROLES if role not in roles]
    if meta.get("has_hem") and "HEM_DETAIL" not in roles:
        missing_roles.append("HEM_DETAIL")

    if missing_roles:
        raise InvalidInputError(f"Missing required roles: {missing_roles}")

    issues = []
    for view in views:
        filename = view.get("filename")
        if not filename:
            issues.append(f"MISSING_FILENAME:{view.get('view_id', 'unknown')}")
            continue
        if not (case_dir / filename).exists():
            issues.append(f"MISSING_FILE:{filename}")

    return {
        "case_id": case_id,
        "meta": meta,
        "raw_case_dir": str(case_dir),
        "issues": issues,
    }
