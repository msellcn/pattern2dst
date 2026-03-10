from __future__ import annotations

from pathlib import Path
from shutil import copyfile

from libs.ir.io import write_json
from libs.utils.paths import preprocessing_dir, raw_case_dir


def run(intake_result: dict, settings) -> dict:
    case_id = intake_result["case_id"]
    meta = intake_result["meta"]
    raw_dir = raw_case_dir(settings, case_id)
    out_dir = preprocessing_dir(settings, case_id)
    out_dir.mkdir(parents=True, exist_ok=True)

    views_out = []
    issues = []

    for view in meta.get("views", []):
        filename = view["filename"]
        src = raw_dir / filename
        stem = Path(filename).stem
        alpha_path = out_dir / f"{stem}.alpha.jpg"
        fg_path = out_dir / f"{stem}.fg.jpg"

        try:
            if src.exists():
                try:
                    copyfile(src, alpha_path)
                    copyfile(src, fg_path)
                except OSError as exc:
                    issues.append(f"COPY_ERROR:{filename}:{exc}")
                    alpha_path.write_bytes(b"")
                    fg_path.write_bytes(b"")
            else:
                issues.append(f"MISSING_SOURCE:{filename}")
                alpha_path.write_bytes(b"")
                fg_path.write_bytes(b"")

            views_out.append(
                {
                    "view_id": view["view_id"],
                    "role": view["role"],
                    "image_path": str(src),
                    "alpha_path": str(alpha_path),
                    "fg_path": str(fg_path),
                    "quality_scores": {
                        "foreground_available": 1.0 if src.exists() else 0.0,
                        "alpha_available": 1.0 if alpha_path.exists() else 0.0,
                    },
                }
            )
        except Exception as exc:  # noqa: BLE001
            issues.append(f"PREPROCESS_ERROR:{filename}:{exc}")

    summary = {
        "backend": "stub_copy",
        "issues": issues,
        "view_count": len(views_out),
    }
    write_json(out_dir / "summary.json", summary)
    return {
        "case_id": case_id,
        "views": views_out,
        "summary": summary,
        "issues": issues,
    }
