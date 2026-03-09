from __future__ import annotations


def run(case_id: str, semantic_ir: dict, machine_profile_ref: str, settings) -> dict:
    return {
        "case_id": case_id,
        "machine_profile_ref": machine_profile_ref,
        "objects": [
            {
                "object_id": "obj_001",
                "semantic_ref": "group_001",
                "stitch_type": "FILL",
                "start_point": [0.0, 0.0],
                "end_point": [1.0, 1.0],
                "density": 0.4,
                "row_spacing": 0.4,
                "stitch_length": 2.5,
                "angle": 0.0,
                "underlay": {"type": "none"},
                "pull_compensation": 0.0,
                "trim_policy": {"type": "default"},
            }
        ],
        "route_order": ["obj_001"],
        "estimated_metrics": {
            "estimated_stitch_count": 10
        },
        "validation_flags": [],
        "version": 1,
    }
