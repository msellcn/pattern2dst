from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image, ImageOps

from libs.ir.io import write_json
from libs.utils.paths import preprocessing_dir, raw_case_dir
from services.preprocessing_service.backends import run_live_rmbg, supports_live_rmbg


@dataclass
class ViewPreprocessResult:
    view_id: str
    role: str
    filename: str
    source_mode: str
    image_path: str
    rmbg_source_path: str
    mask_path: str
    fg_path: str
    image_mode_in: str
    image_mode_out: str
    mask_coverage: float
    issues: list[str]


def _load_image_rgb(path: Path) -> Image.Image:
    img = Image.open(path)
    img = ImageOps.exif_transpose(img)
    if img.mode != "RGB":
        img = img.convert("RGB")
    return img


def _load_rmbg_image(path: Path) -> tuple[Image.Image, str]:
    img = Image.open(path)
    original_mode = img.mode
    return img, original_mode


def _build_mask_from_rgba(rgba: Image.Image) -> Image.Image:
    return rgba.getchannel("A")


def _build_fg_from_source_and_mask(source_rgb: Image.Image, mask: Image.Image) -> Image.Image:
    fg = Image.new("RGB", source_rgb.size, (0, 0, 0))
    fg.paste(source_rgb, mask=mask)
    return fg


def _compute_mask_coverage(mask: Image.Image) -> float:
    hist = mask.histogram()
    total = mask.size[0] * mask.size[1]
    fg_pixels = total - hist[0]
    return fg_pixels / total if total > 0 else 0.0


def _find_existing_rmbg(case_dir: Path, source_filename: str) -> Path | None:
    stem = Path(source_filename).stem
    candidate = case_dir / f"{stem}_rmbg.png"
    return candidate if candidate.exists() else None


def _build_failure_result(
    *,
    view_id: str,
    role: str,
    filename: str,
    source_mode: str,
    image_path: Path,
    rmbg_source_path: Path | None,
    mask_out: Path,
    fg_out: Path,
    issues: list[str],
    image_mode_in: str = "",
) -> ViewPreprocessResult:
    return ViewPreprocessResult(
        view_id=view_id,
        role=role,
        filename=filename,
        source_mode=source_mode,
        image_path=str(image_path),
        rmbg_source_path=str(rmbg_source_path) if rmbg_source_path else "",
        mask_path=str(mask_out),
        fg_path=str(fg_out),
        image_mode_in=image_mode_in,
        image_mode_out="",
        mask_coverage=0.0,
        issues=issues,
    )


def _consume_existing_rmbg(
    *,
    source_rgb: Image.Image,
    rmbg_path: Path,
    filename: str,
) -> tuple[Image.Image, Image.Image, float, str]:
    rmbg_image, original_rmbg_mode = _load_rmbg_image(rmbg_path)
    if original_rmbg_mode != "RGBA":
        raise ValueError(f"UNSUPPORTED_RMBG_MODE:{filename}:{original_rmbg_mode}")

    rgba = rmbg_image
    if rgba.size != source_rgb.size:
        raise ValueError(
            f"SIZE_MISMATCH:{filename}:source={source_rgb.size[0]}x{source_rgb.size[1]}:rmbg={rgba.size[0]}x{rgba.size[1]}"
        )

    mask = _build_mask_from_rgba(rgba)
    fg = _build_fg_from_source_and_mask(source_rgb, mask)
    coverage = _compute_mask_coverage(mask)
    return mask, fg, coverage, original_rmbg_mode


def _run_live_backend(
    *,
    source_rgb: Image.Image,
    filename: str,
    settings,
) -> tuple[Image.Image, Image.Image, float, str]:
    rgba, mask = run_live_rmbg(source_rgb, settings)
    if rgba.mode != "RGBA":
        rgba = rgba.convert("RGBA")
    if mask.mode != "L":
        mask = mask.convert("L")

    if rgba.size != source_rgb.size or mask.size != source_rgb.size:
        raise ValueError(
            f"LIVE_RMBG_SIZE_MISMATCH:{filename}:source={source_rgb.size[0]}x{source_rgb.size[1]}:rgba={rgba.size[0]}x{rgba.size[1]}:mask={mask.size[0]}x{mask.size[1]}"
        )

    fg = _build_fg_from_source_and_mask(source_rgb, mask)
    coverage = _compute_mask_coverage(mask)
    return mask, fg, coverage, rgba.mode


def run(intake_result: dict[str, Any], settings) -> dict[str, Any]:
    case_id = intake_result["case_id"]
    meta = intake_result["meta"]
    case_dir = raw_case_dir(settings, case_id)
    out_dir = preprocessing_dir(settings, case_id)
    out_dir.mkdir(parents=True, exist_ok=True)

    view_results: list[ViewPreprocessResult] = []
    global_issues: list[str] = []

    for view in meta.get("views", []):
        view_id = view["view_id"]
        role = view["role"]
        filename = view["filename"]
        image_path = case_dir / filename
        stem = Path(filename).stem
        mask_out = out_dir / f"{stem}.mask.png"
        fg_out = out_dir / f"{stem}.fg.png"

        if not image_path.exists():
            issues = [f"MISSING_SOURCE:{filename}"]
            global_issues.extend(issues)
            view_results.append(
                _build_failure_result(
                    view_id=view_id,
                    role=role,
                    filename=filename,
                    source_mode="missing_source",
                    image_path=image_path,
                    rmbg_source_path=None,
                    mask_out=mask_out,
                    fg_out=fg_out,
                    issues=issues,
                )
            )
            continue

        try:
            source_rgb = _load_image_rgb(image_path)
        except Exception as exc:  # noqa: BLE001
            issues = [f"SOURCE_LOAD_FAIL:{filename}:{exc}"]
            global_issues.extend(issues)
            view_results.append(
                _build_failure_result(
                    view_id=view_id,
                    role=role,
                    filename=filename,
                    source_mode="source_load_fail",
                    image_path=image_path,
                    rmbg_source_path=None,
                    mask_out=mask_out,
                    fg_out=fg_out,
                    issues=issues,
                )
            )
            continue

        rmbg_path = _find_existing_rmbg(case_dir, filename)
        source_mode = "existing_rmbg"
        try:
            if rmbg_path is not None:
                mask, fg, coverage, image_mode_in = _consume_existing_rmbg(
                    source_rgb=source_rgb,
                    rmbg_path=rmbg_path,
                    filename=filename,
                )
            elif supports_live_rmbg(settings):
                source_mode = f"live_{settings.preprocessing_rmbg_backend}"
                mask, fg, coverage, image_mode_in = _run_live_backend(
                    source_rgb=source_rgb,
                    filename=filename,
                    settings=settings,
                )
            else:
                issues = [f"MISSING_RMBG:{filename}"]
                global_issues.extend(issues)
                view_results.append(
                    _build_failure_result(
                        view_id=view_id,
                        role=role,
                        filename=filename,
                        source_mode="missing_rmbg",
                        image_path=image_path,
                        rmbg_source_path=None,
                        mask_out=mask_out,
                        fg_out=fg_out,
                        issues=issues,
                        image_mode_in=source_rgb.mode,
                    )
                )
                continue

            mask.save(mask_out, format="PNG")
            fg.save(fg_out, format="PNG")

            view_results.append(
                ViewPreprocessResult(
                    view_id=view_id,
                    role=role,
                    filename=filename,
                    source_mode=source_mode,
                    image_path=str(image_path),
                    rmbg_source_path=str(rmbg_path) if rmbg_path else "",
                    mask_path=str(mask_out),
                    fg_path=str(fg_out),
                    image_mode_in=image_mode_in,
                    image_mode_out="RGB",
                    mask_coverage=coverage,
                    issues=[],
                )
            )
        except Exception as exc:  # noqa: BLE001
            issue = str(exc)
            if not issue.startswith(("UNSUPPORTED_RMBG_MODE:", "SIZE_MISMATCH:", "LIVE_RMBG_SIZE_MISMATCH:")):
                issue = f"PREPROCESS_FAIL:{filename}:{issue}"
            issues = [issue]
            global_issues.extend(issues)
            view_results.append(
                _build_failure_result(
                    view_id=view_id,
                    role=role,
                    filename=filename,
                    source_mode=source_mode,
                    image_path=image_path,
                    rmbg_source_path=rmbg_path,
                    mask_out=mask_out,
                    fg_out=fg_out,
                    issues=issues,
                )
            )

    summary = {
        "case_id": case_id,
        "version": 1,
        "views": [
            {
                "view_id": item.view_id,
                "role": item.role,
                "filename": item.filename,
                "source_mode": item.source_mode,
                "image_path": item.image_path,
                "rmbg_source_path": item.rmbg_source_path,
                "mask_path": item.mask_path,
                "fg_path": item.fg_path,
                "image_mode_in": item.image_mode_in,
                "image_mode_out": item.image_mode_out,
                "mask_coverage": item.mask_coverage,
                "issues": item.issues,
            }
            for item in view_results
        ],
        "summary": {
            "total_views": len(view_results),
            "success_views": sum(1 for x in view_results if not x.issues),
            "failed_views": sum(1 for x in view_results if x.issues),
        },
        "issues": global_issues,
    }

    write_json(out_dir / "preprocessing_summary.json", summary)

    views_out = []
    for item in view_results:
        is_available = 1.0 if not item.issues else 0.0
        views_out.append(
            {
                "view_id": item.view_id,
                "role": item.role,
                "image_path": item.image_path,
                "mask_path": item.mask_path,
                "alpha_path": item.mask_path,
                "fg_path": item.fg_path,
                "quality_scores": {
                    "foreground_available": is_available,
                    "mask_available": is_available,
                    "alpha_available": is_available,
                    "mask_coverage": item.mask_coverage,
                },
                "issues": item.issues,
            }
        )

    return {
        "case_id": case_id,
        "views": views_out,
        "summary": summary,
        "issues": global_issues,
    }
