import json
from pathlib import Path

from services.intake_service.service import run as run_intake
from libs.config.settings import Settings


def test_intake_auto_scan_supports_jpeg_and_png(tmp_path: Path) -> None:
    project_root = tmp_path
    datasets_root = project_root / "datasets"
    raw_dir = datasets_root / "raw" / "CASE_TEST_0002"
    raw_dir.mkdir(parents=True, exist_ok=True)

    case_meta = {
        "panel_height": "3.2m",
        "needle_pitch_cm": 36,
        "has_hem": True,
    }
    (raw_dir / "case_meta.json").write_text(json.dumps(case_meta, ensure_ascii=False, indent=2), encoding="utf-8")
    (raw_dir / "full_1.jpeg").write_bytes(b"jpeg")
    (raw_dir / "detail_1.png").write_bytes(b"png")
    (raw_dir / "hem_1.jpg").write_bytes(b"jpg")
    (raw_dir / "detail_1_rmbg.png").write_bytes(b"ignore")

    settings = Settings(
        project_root=project_root,
        data_root=datasets_root,
        output_root=datasets_root / "processed",
        log_level="INFO",
        bria_api_key=None,
    )

    result = run_intake("CASE_TEST_0002", settings)
    filenames = [view["filename"] for view in result["meta"]["views"]]

    assert filenames == ["full_1.jpeg", "detail_1.png", "hem_1.jpg"]
