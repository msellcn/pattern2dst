from __future__ import annotations

import argparse
import json
from pathlib import Path

from libs.config.settings import Settings
from libs.ir.validator import validate_json_file
from libs.ir.io import write_json
from libs.utils.paths import raw_case_dir, benchmark_file
from pipelines.run_full_case.pipeline import run_full_case
from pipelines.build_evidence_pack.pipeline import run_benchmark


def _try_write_placeholder_jpg(path: Path) -> None:
    if path.exists():
        return
    try:
        from PIL import Image  # type: ignore

        path.parent.mkdir(parents=True, exist_ok=True)
        img = Image.new("RGB", (2, 2), (255, 255, 255))
        img.save(path, format="JPEG")
    except Exception:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"")


def create_case(case_id: str, settings: Settings) -> dict:
    case_dir = raw_case_dir(settings, case_id)
    case_dir.mkdir(parents=True, exist_ok=True)

    case_meta = {
        "panel_height": "3.2m",
        "needle_pitch_cm": 36,
        "has_hem": True,
        "notes": "Auto-created placeholder case.",
    }
    write_json(case_dir / "case_meta.json", case_meta, overwrite=False)
    return case_meta


def main() -> int:
    parser = argparse.ArgumentParser(description="pattern2dst CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_create = subparsers.add_parser("create-case", help="Create a placeholder raw case.")
    p_create.add_argument("--case-id", required=True)

    p_validate = subparsers.add_parser("validate-schema", help="Validate JSON against schema.")
    p_validate.add_argument("--schema", required=True)
    p_validate.add_argument("--json-file", required=True)

    p_stub = subparsers.add_parser("run-stub-pipeline", help="Run full stub pipeline.")
    p_stub.add_argument("--case-id", required=True)

    p_bench = subparsers.add_parser("run-m0-m1-benchmark", help="Run minimal M0/M1 benchmark.")
    p_bench.add_argument("--benchmark-json", default=None)

    p_m15_bench = subparsers.add_parser("run-m1-5-benchmark", help="Run M1.5 benchmark.")
    p_m15_bench.add_argument("--benchmark-json", default="datasets/benchmark/m1_5_smoke.json")

    args = parser.parse_args()
    settings = Settings.from_env()

    if args.command == "create-case":
        result = create_case(args.case_id, settings)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    if args.command == "validate-schema":
        validate_json_file(settings.project_root / args.json_file, settings.project_root / args.schema)
        print("OK")
        return 0

    if args.command == "run-stub-pipeline":
        result = run_full_case(args.case_id, settings)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    if args.command == "run-m0-m1-benchmark":
        bench = settings.project_root / args.benchmark_json if args.benchmark_json else benchmark_file(settings)
        result = run_benchmark(bench, settings)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    if args.command == "run-m1-5-benchmark":
        bench = settings.project_root / args.benchmark_json
        result = run_benchmark(bench, settings)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
