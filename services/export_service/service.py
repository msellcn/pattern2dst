from __future__ import annotations

from libs.ir.io import write_json, write_text
from libs.utils.paths import exports_dir


def run(case_id: str, stitch_plan_ir: dict, settings) -> dict:
    out_dir = exports_dir(settings, case_id)
    out_dir.mkdir(parents=True, exist_ok=True)

    dst_path = out_dir / "output.dst"
    write_text(dst_path, "; stub dst file\n", overwrite=True)

    summary = {
        "case_id": case_id,
        "dst_path": str(dst_path),
        "status": "stub_exported",
        "version": 1,
    }
    write_json(out_dir / "export_summary.json", summary)
    return summary
