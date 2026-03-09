from __future__ import annotations


def run(case_id: str, pattern_ir: dict, settings) -> dict:
    return {
        "case_id": case_id,
        "object_groups": [
            {
                "group_id": "group_001",
                "shape_ref": "canonical_panel.body",
                "semantic_type": "FILL",
                "layer_order": 1,
                "guide": {"type": "none"},
                "center": [0.5, 0.5],
                "angle_policy": {"type": "fixed", "value": 0},
                "underlay_policy": {"type": "none"},
                "compensation_policy": {"type": "default"},
            }
        ],
        "routing_hints": [],
        "global_policies": {
            "fill_priority": "default"
        },
        "provenance": {
            "source": "stub"
        },
        "version": 1,
    }
