from __future__ import annotations

from pathlib import Path

from libs.ir.io import write_json
from libs.ir.validator import validate_payload
from libs.utils.paths import processed_case_dir
from pipelines.build_evidence_pack.pipeline import build_evidence_pack
from services.compiler_service.service import run as run_compiler
from services.export_service.service import run as run_export
from services.semantic_service.service import run as run_semantic


def _pattern_schema(settings) -> Path:
    return settings.project_root / "schemas" / "pattern_ir.schema.json"


def _semantic_schema(settings) -> Path:
    return settings.project_root / "schemas" / "semantic_ir.schema.json"


def _stitch_schema(settings) -> Path:
    return settings.project_root / "schemas" / "stitch_plan_ir.schema.json"


def _build_pattern_ir_stub(case_id: str, evidence_pack: dict) -> dict:
    return {
        "case_id": case_id,
        "panel_spec": {
            "panel_height": evidence_pack["input_params"]["panel_height"],
            "needle_pitch_cm": evidence_pack["input_params"]["needle_pitch_cm"],
            "candidate_repeat_widths": ["P_DIV_3", "P_DIV_2", "P", "P_X2", "P_X3"],
        },
        "repeat_hypotheses": [
            {
                "width_type": "P",
                "score_total": 0.5,
                "score_breakdown": {"stub": 0.5},
                "supporting_views": [view["view_id"] for view in evidence_pack["views"]],
            }
        ],
        "regions": [
            {
                "region_id": "region_body_001",
                "region_type": "BODY",
                "boundary": {
                    "type": "bbox",
                    "points": [[0.0, 0.0], [1.0, 1.0]],
                },
                "confidence": 0.5,
            }
        ],
        "fragments": [
            {
                "fragment_id": "frag_001",
                "source_view_ids": [view["view_id"] for view in evidence_pack["views"]],
                "contour": [[0.1, 0.1], [0.2, 0.2]],
                "feature_summary": {"stub": True},
                "confidence": 0.5,
            }
        ],
        "instances": [
            {
                "instance_id": "inst_001",
                "member_fragment_ids": ["frag_001"],
                "transform_to_canonical": {"type": "identity", "params": {}},
                "confidence": 0.5,
            }
        ],
        "canonical_panel": {
            "panel_bbox": [0.0, 0.0, 1.0, 1.0],
            "panel_boundary": [[0.0, 0.0], [1.0, 1.0]],
            "anchor_points": [],
            "motif_groups": [],
        },
        "uncertainty_map": [],
        "review_flags": [],
        "provenance": {"source": "stub"},
        "version": 1,
    }


def run_full_case(case_id: str, settings) -> dict:
    evidence_result = build_evidence_pack(case_id, settings)
    evidence_pack = evidence_result["evidence_pack"]

    pattern_ir = _build_pattern_ir_stub(case_id, evidence_pack)
    validate_payload(pattern_ir, _pattern_schema(settings))

    case_dir = processed_case_dir(settings, case_id)
    write_json(case_dir / "pattern_ir.v1.json", pattern_ir)

    semantic_ir = run_semantic(case_id, pattern_ir, settings)
    validate_payload(semantic_ir, _semantic_schema(settings))
    write_json(case_dir / "semantic_ir.v1.json", semantic_ir)

    stitch_plan_ir = run_compiler(case_id, semantic_ir, "default.machine_profile", settings)
    validate_payload(stitch_plan_ir, _stitch_schema(settings))
    write_json(case_dir / "stitch_plan_ir.v1.json", stitch_plan_ir)

    export_summary = run_export(case_id, stitch_plan_ir, settings)

    return {
        "case_id": case_id,
        "review_state": evidence_result["review_state"],
        "export_summary": export_summary,
    }
