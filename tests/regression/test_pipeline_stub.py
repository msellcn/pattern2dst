import json
from pathlib import Path

from PIL import Image

from libs.config.settings import Settings
from pipelines.run_full_case.pipeline import run_full_case


def test_stub_pipeline_runs_with_existing_rmbg(tmp_path: Path) -> None:
    project_root = tmp_path
    datasets_root = project_root / "datasets"
    raw_dir = datasets_root / "raw" / "CASE_TEST_0001"
    raw_dir.mkdir(parents=True, exist_ok=True)

    case_meta = {
        "panel_height": "3.2m",
        "needle_pitch_cm": 36,
        "has_hem": True,
        "views": [
            {"view_id": "view_panorama_01", "role": "PANORAMA", "filename": "full_1.jpg"},
            {"view_id": "view_core_01", "role": "CORE_DETAIL", "filename": "detail_1.jpg"},
            {"view_id": "view_hem_01", "role": "HEM_DETAIL", "filename": "hem_1.jpg"},
        ],
        "linked_dst_path": "",
        "notes": "",
    }
    (raw_dir / "case_meta.json").write_text(json.dumps(case_meta, ensure_ascii=False, indent=2), encoding="utf-8")

    for stem in ["full_1", "detail_1", "hem_1"]:
        Image.new("RGB", (4, 4), (255, 255, 255)).save(raw_dir / f"{stem}.jpg", format="JPEG")
        rgba = Image.new("RGBA", (4, 4), (255, 255, 255, 0))
        rgba.putpixel((1, 1), (255, 255, 255, 255))
        rgba.save(raw_dir / f"{stem}_rmbg.png", format="PNG")

    schemas_dir = project_root / "schemas"
    examples_dir = schemas_dir / "examples"
    schemas_dir.mkdir(parents=True, exist_ok=True)
    examples_dir.mkdir(parents=True, exist_ok=True)

    repo_root = Path(__file__).resolve().parents[2]
    for name in [
        "evidence_pack.schema.json",
        "pattern_ir.schema.json",
        "review_state.schema.json",
        "semantic_ir.schema.json",
        "stitch_plan_ir.schema.json",
    ]:
        (schemas_dir / name).write_text((repo_root / "schemas" / name).read_text(encoding="utf-8"), encoding="utf-8")

    settings = Settings(
        project_root=project_root,
        data_root=datasets_root,
        output_root=datasets_root / "processed",
        log_level="INFO",
        bria_api_key=None,
    )

    result = run_full_case("CASE_TEST_0001", settings)
    case_dir = datasets_root / "processed" / "CASE_TEST_0001"

    assert result["case_id"] == "CASE_TEST_0001"
    assert (case_dir / "evidence_pack.json").exists()
    assert (case_dir / "pattern_ir.v1.json").exists()
    assert (case_dir / "semantic_ir.v1.json").exists()
    assert (case_dir / "stitch_plan_ir.v1.json").exists()
    assert (case_dir / "preprocessing" / "full_1.mask.png").exists()
    assert (case_dir / "preprocessing" / "preprocessing_summary.json").exists()
