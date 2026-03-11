import json
from pathlib import Path

from PIL import Image

from libs.config.settings import Settings
from services.intake_service.service import run as run_intake
from services.preprocessing_service import service as preprocessing_service
from services.preprocessing_service.service import run as run_preprocessing


def test_preprocessing_existing_rmbg_creates_mask_fg_and_summary(tmp_path: Path) -> None:
    project_root = tmp_path
    datasets_root = project_root / "datasets"
    raw_dir = datasets_root / "raw" / "CASE_TEST_0003"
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
    }
    (raw_dir / "case_meta.json").write_text(json.dumps(case_meta, ensure_ascii=False, indent=2), encoding="utf-8")

    for stem, color in [("full_1", (255, 0, 0)), ("detail_1", (0, 255, 0)), ("hem_1", (0, 0, 255))]:
        Image.new("RGB", (4, 4), color).save(raw_dir / f"{stem}.jpg", format="JPEG")
        rgba = Image.new("RGBA", (4, 4), color + (0,))
        rgba.putpixel((1, 1), color + (255,))
        rgba.putpixel((2, 2), color + (255,))
        rgba.save(raw_dir / f"{stem}_rmbg.png", format="PNG")

    settings = Settings(
        project_root=project_root,
        data_root=datasets_root,
        output_root=datasets_root / "processed",
        log_level="INFO",
        bria_api_key=None,
    )

    intake_result = run_intake("CASE_TEST_0003", settings)
    result = run_preprocessing(intake_result, settings)

    assert result["summary"]["summary"]["success_views"] == 3
    assert result["issues"] == []

    preprocessing_dir = datasets_root / "processed" / "CASE_TEST_0003" / "preprocessing"
    assert (preprocessing_dir / "full_1.mask.png").exists()
    assert (preprocessing_dir / "full_1.fg.png").exists()
    assert (preprocessing_dir / "preprocessing_summary.json").exists()


def test_preprocessing_uses_live_backend_when_enabled(tmp_path: Path, monkeypatch) -> None:
    project_root = tmp_path
    datasets_root = project_root / "datasets"
    raw_dir = datasets_root / "raw" / "CASE_TEST_0004"
    raw_dir.mkdir(parents=True, exist_ok=True)

    case_meta = {
        "panel_height": "3.2m",
        "needle_pitch_cm": 36,
        "has_hem": False,
        "views": [
            {"view_id": "view_panorama_01", "role": "PANORAMA", "filename": "full_1.jpg"},
            {"view_id": "view_core_01", "role": "CORE_DETAIL", "filename": "detail_1.jpg"},
        ],
    }
    (raw_dir / "case_meta.json").write_text(json.dumps(case_meta, ensure_ascii=False, indent=2), encoding="utf-8")

    for stem in ["full_1", "detail_1"]:
        Image.new("RGB", (4, 4), (120, 80, 40)).save(raw_dir / f"{stem}.jpg", format="JPEG")

    def fake_live_rmbg(source_rgb: Image.Image, settings: Settings):
        mask = Image.new("L", source_rgb.size, 0)
        mask.putpixel((1, 1), 255)
        rgba = source_rgb.copy().convert("RGBA")
        rgba.putalpha(mask)
        return rgba, mask

    monkeypatch.setattr(preprocessing_service, "supports_live_rmbg", lambda settings: True)
    monkeypatch.setattr(preprocessing_service, "run_live_rmbg", fake_live_rmbg)

    settings = Settings(
        project_root=project_root,
        data_root=datasets_root,
        output_root=datasets_root / "processed",
        log_level="INFO",
        bria_api_key=None,
        preprocessing_rmbg_backend="local_bria",
    )

    intake_result = run_intake("CASE_TEST_0004", settings)
    result = run_preprocessing(intake_result, settings)

    assert result["summary"]["summary"]["success_views"] == 2
    assert all(view["source_mode"] == "live_local_bria" for view in result["summary"]["views"])
