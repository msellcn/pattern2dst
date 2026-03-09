from __future__ import annotations

from libs.exceptions.errors import InvalidInputError
from libs.ir.io import read_json
from libs.utils.paths import raw_case_dir


REQUIRED_BASE_ROLES = {"PANORAMA", "CORE_DETAIL"}


def run(case_id: str, settings) -> dict:
    case_dir = raw_case_dir(settings, case_id)
    meta_path = case_dir / "case_meta.json"
    if not meta_path.exists():
        raise InvalidInputError(f"Missing case_meta.json for {case_id}")

    meta = read_json(meta_path)
    views = meta.get("views", [])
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
