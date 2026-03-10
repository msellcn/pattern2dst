from __future__ import annotations

from pathlib import Path

from libs.exceptions.errors import InvalidInputError
from libs.ir.io import read_json
from libs.utils.paths import raw_case_dir


REQUIRED_BASE_ROLES = {"PANORAMA", "CORE_DETAIL"}


def _auto_scan_views(case_dir: Path):
    views = []

    # panorama
    for i, p in enumerate(sorted(case_dir.glob("full_*.jpg")), 1):
        views.append({
            "view_id": f"view_panorama_{i:02d}",
            "role": "PANORAMA",
            "filename": p.name
        })

    # core detail
    for i, p in enumerate(sorted(case_dir.glob("detail_*.jpg")), 1):
        views.append({
            "view_id": f"view_core_{i:02d}",
            "role": "CORE_DETAIL",
            "filename": p.name
        })

    # hem
    for i, p in enumerate(sorted(case_dir.glob("hem_*.jpg")), 1):
        views.append({
            "view_id": f"view_hem_{i:02d}",
            "role": "HEM_DETAIL",
            "filename": p.name
        })

    return views


def run(case_id: str, settings) -> dict:
    case_dir = raw_case_dir(settings, case_id)
    meta_path = case_dir / "case_meta.json"

    if not meta_path.exists():
        raise InvalidInputError(f"Missing case_meta.json for {case_id}")

    meta = read_json(meta_path)

    # 如果 metadata 没有 views，就自动扫描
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