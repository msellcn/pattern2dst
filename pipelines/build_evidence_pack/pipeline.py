from __future__ import annotations

import json
from pathlib import Path

from libs.ir.io import write_json
from libs.ir.validator import validate_payload
from libs.utils.paths import previews_dir, processed_case_dir
from services.geometry_service.service import run as run_geometry
from services.intake_service.service import run as run_intake
from services.preprocessing_service.service import run as run_preprocessing
from services.review_service.service import run as run_review


def _evidence_pack_schema(settings) -> Path:
    return settings.project_root / "schemas" / "evidence_pack.schema.json"


def _review_schema(settings) -> Path:
    return settings.project_root / "schemas" / "review_state.schema.json"


def build_evidence_pack(case_id: str, settings) -> dict:
    intake_result = run_intake(case_id, settings)
    preprocessing_result = run_preprocessing(intake_result, settings)
    geometry_result = run_geometry(preprocessing_result, settings)

    meta = intake_result["meta"]
    geom_map = {item["view_id"]: item for item in geometry_result["views"]}

    views = []
    for view in preprocessing_result["views"]:
        g = geom_map[view["view_id"]]

        views.append(
            {
                "view_id": view["view_id"],
                "role": view["role"],
                "image_path": view["image_path"],
                "mask_path": view["mask_path"],
                "alpha_path": view["alpha_path"],  # compatibility field
                "fg_path": view["fg_path"],
                "quality_scores": view["quality_scores"],
                "geometry_meta": g["geometry_meta"],
                "crop_meta": g["crop_meta"],
            }
        )

    issues: list[str] = []
    issues.extend(intake_result.get("issues", []))
    issues.extend(preprocessing_result.get("issues", []))
    issues.extend(geometry_result.get("issues", []))

    evidence_pack = {
        "case_id": case_id,
        "input_params": {
            "panel_height": meta["panel_height"],
            "needle_pitch_cm": meta["needle_pitch_cm"],
        },
        "views": views,
        "preprocessing_summary": preprocessing_result["summary"],
        "issues": issues,
        "version": 1,
    }

    validate_payload(evidence_pack, _evidence_pack_schema(settings))

    case_dir = processed_case_dir(settings, case_id)
    case_dir.mkdir(parents=True, exist_ok=True)
    write_json(case_dir / "evidence_pack.json", evidence_pack)

    review_state = run_review(case_id, evidence_pack, settings)
    validate_payload(review_state, _review_schema(settings))
    write_json(case_dir / "review_state.json", review_state)

    preview_dir = previews_dir(settings, case_id)
    preview_dir.mkdir(parents=True, exist_ok=True)
    write_json(
        preview_dir / "preview_manifest.json",
        {
            "case_id": case_id,
            "images": [
                {
                    "view_id": v["view_id"],
                    "image_path": v["image_path"],
                    "mask_path": v["mask_path"],
                    "alpha_path": v["alpha_path"],
                    "fg_path": v["fg_path"],
                }
                for v in views
            ],
            "version": 1,
        },
    )

    return {
        "case_id": case_id,
        "evidence_pack": evidence_pack,
        "review_state": review_state,
    }


def run_benchmark(benchmark_json: Path, settings) -> dict:
    payload = json.loads(benchmark_json.read_text(encoding="utf-8"))
    cases = payload.get("cases", [])
    results = []

    for item in cases:
        case_id = item["case_id"]
        try:
            result = build_evidence_pack(case_id, settings)
            results.append(
                {
                    "case_id": case_id,
                    "status": "ok",
                    "review_status": result["review_state"]["status"],
                }
            )
        except Exception as exc:  # noqa: BLE001
            results.append(
                {
                    "case_id": case_id,
                    "status": "error",
                    "error": str(exc),
                }
            )

    return {
        "benchmark_file": str(benchmark_json),
        "results": results,
        "summary": {
            "total": len(results),
            "ok": sum(1 for x in results if x["status"] == "ok"),
            "error": sum(1 for x in results if x["status"] == "error"),
        },
    }