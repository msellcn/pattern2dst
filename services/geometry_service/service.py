from __future__ import annotations

from libs.ir.io import write_json
from libs.utils.paths import geometry_dir


def run(preprocessing_result: dict, settings) -> dict:
    case_id = preprocessing_result["case_id"]
    out_dir = geometry_dir(settings, case_id)
    out_dir.mkdir(parents=True, exist_ok=True)

    views_out = []
    for view in preprocessing_result["views"]:
        views_out.append(
            {
                "view_id": view["view_id"],
                "role": view["role"],
                "geometry_meta": {
                    "rotation_deg": 0.0,
                    "scale_hint": 1.0,
                    "canonical_transform": {
                        "type": "identity",
                        "params": {},
                    },
                },
                "crop_meta": {
                    "bbox_norm": [0.0, 0.0, 1.0, 1.0],
                },
            }
        )

    summary = {
        "backend": "stub_identity",
        "issues": [],
        "view_count": len(views_out),
    }
    write_json(out_dir / "summary.json", summary)
    return {
        "case_id": case_id,
        "views": views_out,
        "summary": summary,
        "issues": [],
    }
