#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Bootstrap script for pattern2dst.

Usage:
  python bootstrap_pattern2dst.py
  python bootstrap_pattern2dst.py --project-name pattern2dst --root .
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from textwrap import dedent

PROJECT_NAME_DEFAULT = "pattern2dst"


# -----------------------------
# Helpers
# -----------------------------
def d(text: str) -> str:
    return dedent(text).lstrip("\n")


def log(msg: str) -> None:
    print(msg)


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def write_text_if_missing(path: Path, content: str) -> None:
    if path.exists():
        log(f"[SKIP] {path}")
        return
    ensure_dir(path.parent)
    path.write_text(content, encoding="utf-8", newline="\n")
    log(f"[CREATE] {path}")


def write_json_if_missing(path: Path, obj: dict | list) -> None:
    if path.exists():
        log(f"[SKIP] {path}")
        return
    ensure_dir(path.parent)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    log(f"[CREATE] {path}")


def write_bytes_if_missing(path: Path, data: bytes) -> None:
    if path.exists():
        log(f"[SKIP] {path}")
        return
    ensure_dir(path.parent)
    path.write_bytes(data)
    log(f"[CREATE] {path}")


def write_placeholder_jpg_if_missing(path: Path) -> None:
    """
    Try to create a tiny valid JPEG if Pillow exists.
    Otherwise create an empty placeholder file.
    """
    if path.exists():
        log(f"[SKIP] {path}")
        return

    ensure_dir(path.parent)
    try:
        from PIL import Image  # type: ignore

        img = Image.new("RGB", (2, 2), (255, 255, 255))
        img.save(path, format="JPEG")
        log(f"[CREATE] {path} (valid tiny JPEG)")
    except Exception:
        path.write_bytes(b"")
        log(f"[CREATE] {path} (empty placeholder; replace with real image later)")


# -----------------------------
# Content builders
# -----------------------------
def build_pyproject_toml(project_name: str) -> str:
    return d(f"""
    [build-system]
    requires = ["setuptools>=68", "wheel"]
    build-backend = "setuptools.build_meta"

    [project]
    name = "{project_name}"
    version = "0.1.0"
    description = "pattern2dst bootstrap project"
    readme = "README.md"
    requires-python = ">=3.11"
    dependencies = [
      "jsonschema>=4.21.1"
    ]

    [project.optional-dependencies]
    dev = [
      "pytest>=8.0.0",
      "ruff>=0.6.0",
      "mypy>=1.10.0"
    ]

    [tool.pytest.ini_options]
    testpaths = ["tests"]
    pythonpath = ["."]
    addopts = "-q"

    [tool.ruff]
    line-length = 100
    target-version = "py311"

    [tool.mypy]
    python_version = "3.11"
    ignore_missing_imports = true
    warn_unused_ignores = true
    disallow_untyped_defs = false

    [tool.setuptools]
    include-package-data = true
    """)


def build_readme(project_name: str) -> str:
    return d(f"""
    # {project_name}

    `pattern2dst` 是一个围绕 **多图证据包 → Pattern IR → Semantic IR → Stitch Plan IR → DST 导出**
    主链搭建的刺绣花型平台项目。

    ## 当前阶段

    当前只聚焦：

    - Milestone 0：仓库定型与契约冻结
    - Milestone 1：Evidence Pack 最小闭环打通

    ## 本地启动

    ```bash
    python -m venv .venv
    .venv\\Scripts\\activate
    pip install -e ".[dev]"
    python -m apps.cli.main validate-schema --schema schemas/evidence_pack.schema.json --json-file schemas/examples/evidence_pack.example.json
    python -m apps.cli.main run-stub-pipeline --case-id CASE_000001
    ```

    ## 文档入口

    - `docs/product/platform_prd.md`
    - `docs/architecture/module_boundaries.md`
    - `docs/architecture/runtime_data_flow.md`
    - `docs/architecture/ir_design.md`
    - `docs/engineering/roadmap_v1.md`
    - `docs/engineering/execution_plan_m0_m1.md`
    """)


def build_gitignore() -> str:
    return d("""
    .venv/
    __pycache__/
    .pytest_cache/
    .mypy_cache/
    .ruff_cache/
    dist/
    build/
    .env
    *.pyc
    *.pyo
    *.pyd
    *.log
    """)


def build_env_example() -> str:
    return d("""
    APP_ENV=dev
    DATA_ROOT=datasets
    OUTPUT_ROOT=datasets/processed
    LOG_LEVEL=INFO
    BRIA_API_KEY=
    """)


def build_makefile() -> str:
    return d("""
    .PHONY: install test lint typecheck run-cli

    install:
    \tpip install -e ".[dev]"

    test:
    \tpytest

    lint:
    \truff check .

    typecheck:
    \tmypy .

    run-cli:
    \tpython -m apps.cli.main --help
    """)


def build_platform_prd() -> str:
    return d("""
    # Platform PRD

    ## 1. 项目定位

    平台面向窗帘刺绣照片到单门幅花型重建、有限编辑、工艺语义派生与 DST 导出的完整链路。

    ## 2. 输入

    - 至少 1 张全景图
    - 至少 1 张核心细节图
    - 若存在下摆，至少 1 张下摆图
    - 参数：
      - 门幅：2.8m / 3.2m / 3.4m
      - 针距：18cm / 36cm

    ## 3. 输出

    - Evidence Pack
    - Pattern IR
    - Review State
    - Semantic IR
    - Stitch Plan IR
    - DST / 预览 / 调试产物

    ## 4. 当前阶段范围

    - M0：仓库定型与契约冻结
    - M1：Evidence Pack 最小闭环

    ## 5. 当前阶段明确不做的事

    1. 不做端到端 photo → DST 黑盒主链
    2. 不做检索增强正式接入
    3. 不做复杂前端交互
    4. 不做复杂编译策略优化
    5. 不做大规模模型训练
    """)


def build_module_boundaries() -> str:
    return d("""
    # Module Boundaries

    ## 架构原则

    1. 感知层、重建层、工艺层、编译层严格解耦
    2. 所有自动结果与人工修正围绕 IR 展开
    3. 候选排序优先于单点真值硬判
    4. 平台必须支持 AUTO / USER_REVIEW / ENGINEER_REVIEW 三态
    5. 新仓库承接旧知识，不承接旧混乱形态

    ## 边界

    - intake_service：输入校验与 case 建档
    - preprocessing_service：前景提纯、alpha、质量信息
    - geometry_service：最小几何信息与归一化接口
    - repeat_service：后续接入，不在 M0/M1 实现
    - reconstruction_service：后续接入，不在 M0/M1 实现
    - review_service：审核状态与失败归因
    - semantic_service：Pattern IR → Semantic IR
    - compiler_service：Semantic IR → Stitch Plan IR
    - export_service：导出与摘要

    ## 禁止事项

    - 感知层直接输出 DST
    - 编译层直接读原始 bitmap 决定核心语义
    - 实验脚本直接进入主链
    """)


def build_runtime_data_flow() -> str:
    return d("""
    # Runtime Data Flow

    ```text
    用户上传多图 + 参数
      -> intake_service
      -> preprocessing_service
      -> geometry_service
      -> evidence_pack.json
      -> pattern_ir.v1.json (stub in M0/M1)
      -> review_state.json
      -> semantic_ir.v1.json (stub in M0/M1)
      -> stitch_plan_ir.v1.json (stub in M0/M1)
      -> export summary / stub dst
    ```

    当前阶段重点是：
    - 主链闭环可运行
    - 中间文件合法落盘
    - 失败状态可见
    """)


def build_ir_design() -> str:
    return d("""
    # IR Design

    ## 核心 IR

    1. Evidence Pack
    2. Pattern IR
    3. Review State
    4. Semantic IR
    5. Stitch Plan IR
    6. Machine Profile

    ## 角色关系

    - Evidence Pack：感知层输入汇总
    - Pattern IR：单门幅结构重建结果
    - Review State：审核/流转状态
    - Semantic IR：刺绣语义对象层
    - Stitch Plan IR：编译前对象级走线层
    - Machine Profile：机型与默认工艺参数

    详细字段以 `schemas/*.schema.json` 为准。
    """)


def build_repo_convention() -> str:
    return d("""
    # Repo Convention

    ## 顶层目录职责

    - `docs/`：仍然生效的设计与执行文档
    - `schemas/`：正式 JSON Schema
    - `configs/`：非代码配置
    - `apps/`：入口层
    - `services/`：服务边界层
    - `libs/`：可复用无状态能力
    - `pipelines/`：流程编排
    - `datasets/`：数据资产
    - `evaluations/`：评测入口
    - `tests/`：测试
    - `experiments/`：实验性代码
    - `legacy_refs/`：旧资产索引与映射

    ## 规则

    1. 实验代码不得直接进入主链
    2. 阈值与规则不得散落在随机脚本中
    3. 所有 IR 文件必须可由 schema 校验
    4. 新功能先找落点，再写代码
    """)


def build_dataset_convention() -> str:
    return d("""
    # Dataset Convention

    ## case_id 规则

    使用 `CASE_000001` 形式。

    ## 目录规范

    - `datasets/raw/<case_id>/`：原始输入
    - `datasets/processed/<case_id>/`：处理产物
    - `datasets/benchmark/`：benchmark 清单
    - `datasets/annotations/`：标注（后续扩展）

    ## case_meta.json 最小字段

    - `case_id`
    - `panel_height`
    - `needle_pitch_cm`
    - `has_hem`
    - `views`
    - `linked_dst_path`
    - `notes`

    ## views 最小字段

    - `view_id`
    - `role`
    - `filename`
    """)


def build_roadmap_v1() -> str:
    return d("""
    # Roadmap v1

    ## 1. 当前阶段

    当前只展开：

    - Milestone 0：仓库定型与契约冻结
    - Milestone 1：Evidence Pack 最小闭环打通

    详细执行清单见：
    - `docs/engineering/execution_plan_m0_m1.md`

    ## 2. 里程碑总览

    - M0：仓库定型与契约冻结
    - M1：Evidence Pack 最小闭环打通
    - M2：离散周期假设 + Pattern IR 初版
    - M3：用户有限编辑 + 工程师接管闭环
    - M4：Semantic IR + Stitch Plan IR + DST 初版导出

    ## 3. 当前阶段退出条件

    - schema v1 冻结
    - case 规范冻结
    - walking skeleton 可跑通
    - 3 个真实 case 可稳定生成 evidence_pack（后续补齐）
    - 至少 1 个失败 case 有明确 review_state
    """)


def build_execution_plan() -> str:
    return d("""
    # Execution Plan for M0 / M1

    ## 执行原则

    1. 先契约，后实现
    2. 先主链闭环，后模块优化
    3. 先可跑通，后追求精度
    4. 先让失败可见，后提升成功率

    ## M0 重点

    - 新仓库初始化
    - 文档与目录职责冻结
    - schema v1 冻结
    - case 规范与 benchmark 最小集冻结
    - 工程底座建立
    - walking skeleton 打通

    ## M1 重点

    - intake_service 最小版
    - preprocessing_service 最小版
    - geometry_service 最小版
    - evidence_pack 写入
    - debug preview / 摘要
    - review_state 初版
    - batch runner 初版
    """)


def build_algorithms_readme() -> str:
    return d("""
    # Algorithms

    当前阶段不在此目录落复杂算法实现，只放算法设计与后续接入说明。

    后续将补充：
    - repeat hypothesis engine
    - reconstruction
    - retrieval prior（方案 B）
    """)


def build_experiments_readme() -> str:
    return d("""
    # Experiments

    仅允许放探索性代码。
    未进入正式评审与验收的逻辑，不得直接进入主链。
    """)


def build_legacy_refs_readme() -> str:
    return d("""
    # Legacy Refs

    用于记录旧项目的重要文件摘要、迁移决策、弃用逻辑与反例清单。

    这里只承接旧资产的知识索引，不承接旧主链代码形态。
    """)


def build_apps_init() -> str:
    return ""


def build_cli_main() -> str:
    return d("""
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
            "case_id": case_id,
            "panel_height": "3.2m",
            "needle_pitch_cm": 36,
            "has_hem": True,
            "views": [
                {"view_id": "view_panorama_01", "role": "PANORAMA", "filename": "panorama_01.jpg"},
                {"view_id": "view_core_01", "role": "CORE_DETAIL", "filename": "core_01.jpg"},
                {"view_id": "view_hem_01", "role": "HEM_DETAIL", "filename": "hem_01.jpg"},
            ],
            "linked_dst_path": "",
            "notes": "Auto-created placeholder case."
        }
        write_json(case_dir / "case_meta.json", case_meta, overwrite=False)
        _try_write_placeholder_jpg(case_dir / "panorama_01.jpg")
        _try_write_placeholder_jpg(case_dir / "core_01.jpg")
        _try_write_placeholder_jpg(case_dir / "hem_01.jpg")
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

        return 1


    if __name__ == "__main__":
        raise SystemExit(main())
    """)


def build_settings_py() -> str:
    return d("""
    from __future__ import annotations

    import os
    from dataclasses import dataclass
    from pathlib import Path


    def _resolve_path(value: str | None, project_root: Path, default_relative: str) -> Path:
        raw = value or default_relative
        path = Path(raw)
        if path.is_absolute():
            return path
        return (project_root / path).resolve()


    @dataclass(frozen=True)
    class Settings:
        project_root: Path
        data_root: Path
        output_root: Path
        log_level: str
        bria_api_key: str | None

        @classmethod
        def from_env(cls, project_root: str | Path | None = None) -> "Settings":
            root = Path(project_root).resolve() if project_root else Path(__file__).resolve().parents[2]
            data_root = _resolve_path(os.getenv("DATA_ROOT"), root, "datasets")
            output_root = _resolve_path(os.getenv("OUTPUT_ROOT"), root, "datasets/processed")
            log_level = os.getenv("LOG_LEVEL", "INFO")
            bria_api_key = os.getenv("BRIA_API_KEY") or None
            return cls(
                project_root=root,
                data_root=data_root,
                output_root=output_root,
                log_level=log_level,
                bria_api_key=bria_api_key,
            )
    """)


def build_logger_py() -> str:
    return d("""
    from __future__ import annotations

    import logging


    def get_logger(name: str, level: str = "INFO") -> logging.Logger:
        logger = logging.getLogger(name)
        if logger.handlers:
            return logger

        logger.setLevel(getattr(logging, level.upper(), logging.INFO))
        handler = logging.StreamHandler()
        formatter = logging.Formatter("[%(levelname)s] %(name)s - %(message)s")
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.propagate = False
        return logger
    """)


def build_io_py() -> str:
    return d("""
    from __future__ import annotations

    import json
    from pathlib import Path
    from typing import Any


    def ensure_parent(path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)


    def read_json(path: Path) -> Any:
        return json.loads(path.read_text(encoding="utf-8"))


    def write_json(path: Path, data: Any, overwrite: bool = True) -> None:
        if path.exists() and not overwrite:
            return
        ensure_parent(path)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")


    def write_text(path: Path, text: str, overwrite: bool = True) -> None:
        if path.exists() and not overwrite:
            return
        ensure_parent(path)
        path.write_text(text, encoding="utf-8", newline="\\n")
    """)


def build_validator_py() -> str:
    return d("""
    from __future__ import annotations

    import json
    from pathlib import Path
    from typing import Any

    import jsonschema


    def load_schema(schema_path: Path) -> dict[str, Any]:
        return json.loads(schema_path.read_text(encoding="utf-8"))


    def validate_payload(payload: Any, schema_path: Path) -> None:
        schema = load_schema(schema_path)
        jsonschema.validate(instance=payload, schema=schema)


    def validate_json_file(json_file: Path, schema_path: Path) -> None:
        payload = json.loads(json_file.read_text(encoding="utf-8"))
        validate_payload(payload, schema_path)
    """)


def build_errors_py() -> str:
    return d("""
    class Pattern2DstError(Exception):
        pass


    class InvalidInputError(Pattern2DstError):
        pass


    class SchemaValidationError(Pattern2DstError):
        pass


    class PipelineExecutionError(Pattern2DstError):
        pass
    """)


def build_paths_py() -> str:
    return d("""
    from __future__ import annotations

    from pathlib import Path

    from libs.config.settings import Settings


    def raw_root(settings: Settings) -> Path:
        return settings.data_root / "raw"


    def processed_root(settings: Settings) -> Path:
        return settings.output_root


    def benchmark_root(settings: Settings) -> Path:
        return settings.data_root / "benchmark"


    def annotations_root(settings: Settings) -> Path:
        return settings.data_root / "annotations"


    def raw_case_dir(settings: Settings, case_id: str) -> Path:
        return raw_root(settings) / case_id


    def processed_case_dir(settings: Settings, case_id: str) -> Path:
        return processed_root(settings) / case_id


    def preprocessing_dir(settings: Settings, case_id: str) -> Path:
        return processed_case_dir(settings, case_id) / "preprocessing"


    def geometry_dir(settings: Settings, case_id: str) -> Path:
        return processed_case_dir(settings, case_id) / "geometry"


    def previews_dir(settings: Settings, case_id: str) -> Path:
        return processed_case_dir(settings, case_id) / "previews"


    def exports_dir(settings: Settings, case_id: str) -> Path:
        return processed_case_dir(settings, case_id) / "exports"


    def benchmark_file(settings: Settings) -> Path:
        return benchmark_root(settings) / "m0_m1_minimal_cases.json"
    """)


def build_intake_service() -> str:
    return d("""
    from __future__ import annotations

    from libs.exceptions.errors import InvalidInputError
    from libs.ir.io import read_json
    from libs.utils.paths import raw_case_dir


    REQUIRED_BASE_ROLES = {"PANORAMA", "CORE_DETAIL"}


    def run(case_id: str, settings) -> dict:
        case_dir = raw_case_dir(settings, case_id)
        meta_path = case_dir / "case_meta.json"
        if not meta_path.exists():
            raise InvalidInputError(f"Missing case_meta.json for {case_id}")

        meta = read_json(meta_path)
        views = meta.get("views", [])
        roles = {view.get("role") for view in views}

        missing_roles = [role for role in REQUIRED_BASE_ROLES if role not in roles]
        if meta.get("has_hem") and "HEM_DETAIL" not in roles:
            missing_roles.append("HEM_DETAIL")

        if missing_roles:
            raise InvalidInputError(f"Missing required roles: {missing_roles}")

        issues = []
        for view in views:
            filename = view.get("filename")
            if not filename:
                issues.append(f"MISSING_FILENAME:{view.get('view_id', 'unknown')}")
                continue
            if not (case_dir / filename).exists():
                issues.append(f"MISSING_FILE:{filename}")

        return {
            "case_id": case_id,
            "meta": meta,
            "raw_case_dir": str(case_dir),
            "issues": issues,
        }
    """)


def build_preprocessing_service() -> str:
    return d("""
    from __future__ import annotations

    from pathlib import Path
    from shutil import copyfile

    from libs.ir.io import write_json
    from libs.utils.paths import preprocessing_dir, raw_case_dir


    def run(intake_result: dict, settings) -> dict:
        case_id = intake_result["case_id"]
        meta = intake_result["meta"]
        raw_dir = raw_case_dir(settings, case_id)
        out_dir = preprocessing_dir(settings, case_id)
        out_dir.mkdir(parents=True, exist_ok=True)

        views_out = []
        issues = []

        for view in meta.get("views", []):
            filename = view["filename"]
            src = raw_dir / filename
            stem = Path(filename).stem
            alpha_path = out_dir / f"{stem}.alpha.jpg"
            fg_path = out_dir / f"{stem}.fg.jpg"

            if src.exists():
                copyfile(src, alpha_path)
                copyfile(src, fg_path)
            else:
                issues.append(f"MISSING_SOURCE:{filename}")
                alpha_path.write_bytes(b"")
                fg_path.write_bytes(b"")

            views_out.append(
                {
                    "view_id": view["view_id"],
                    "role": view["role"],
                    "image_path": str(src),
                    "alpha_path": str(alpha_path),
                    "fg_path": str(fg_path),
                    "quality_scores": {
                        "foreground_available": 1.0 if src.exists() else 0.0,
                        "alpha_available": 1.0 if alpha_path.exists() else 0.0,
                    },
                }
            )

        summary = {
            "backend": "stub_copy",
            "issues": issues,
            "view_count": len(views_out),
        }
        write_json(out_dir / "summary.json", summary)
        return {
            "case_id": case_id,
            "views": views_out,
            "summary": summary,
            "issues": issues,
        }
    """)


def build_geometry_service() -> str:
    return d("""
    from __future__ import annotations

    from libs.ir.io import write_json
    from libs.utils.paths import geometry_dir


    def run(preprocessing_result: dict, settings) -> dict:
        case_id = preprocessing_result["case_id"]
        out_dir = geometry_dir(settings, case_id)
        out_dir.mkdir(parents=True, exist_ok=True)

        views_out = []
        for view in preprocessing_result["views"]:
            views_out.append(
                {
                    "view_id": view["view_id"],
                    "role": view["role"],
                    "geometry_meta": {
                        "rotation_deg": 0.0,
                        "scale_hint": 1.0,
                        "canonical_transform": {
                            "type": "identity",
                            "params": {},
                        },
                    },
                    "crop_meta": {
                        "bbox_norm": [0.0, 0.0, 1.0, 1.0],
                    },
                }
            )

        summary = {
            "backend": "stub_identity",
            "issues": [],
            "view_count": len(views_out),
        }
        write_json(out_dir / "summary.json", summary)
        return {
            "case_id": case_id,
            "views": views_out,
            "summary": summary,
            "issues": [],
        }
    """)


def build_review_service() -> str:
    return d("""
    from __future__ import annotations


    def run(case_id: str, evidence_pack: dict, settings) -> dict:
        issues = list(evidence_pack.get("issues", []))

        if any(str(item).startswith("MISSING_FILE") for item in issues):
            status = "NEED_MORE_INPUT"
            required_actions = ["补充缺失原始图片"]
        elif issues:
            status = "ENGINEER_REVIEW"
            required_actions = ["检查 Evidence Pack 生成异常"]
        else:
            status = "USER_REVIEW"
            required_actions = ["人工确认当前结果"]

        return {
            "case_id": case_id,
            "status": status,
            "blocking_reasons": issues,
            "confidence_summary": {
                "overall": 0.5 if status != "USER_REVIEW" else 0.8
            },
            "required_actions": required_actions,
            "assigned_to": "",
            "history": [
                {
                    "event": "review_initialized",
                    "status": status,
                }
            ],
            "version": 1,
        }
    """)


def build_semantic_service() -> str:
    return d("""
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
    """)


def build_compiler_service() -> str:
    return d("""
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
    """)


def build_export_service() -> str:
    return d("""
    from __future__ import annotations

    from libs.ir.io import write_json, write_text
    from libs.utils.paths import exports_dir


    def run(case_id: str, stitch_plan_ir: dict, settings) -> dict:
        out_dir = exports_dir(settings, case_id)
        out_dir.mkdir(parents=True, exist_ok=True)

        dst_path = out_dir / "output.dst"
        write_text(dst_path, "; stub dst file\\n", overwrite=True)

        summary = {
            "case_id": case_id,
            "dst_path": str(dst_path),
            "status": "stub_exported",
            "version": 1,
        }
        write_json(out_dir / "export_summary.json", summary)
        return summary
    """)


def build_build_evidence_pack_pipeline() -> str:
    return d("""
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
                    "alpha_path": view["alpha_path"],
                    "fg_path": view["fg_path"],
                    "quality_scores": view["quality_scores"],
                    "geometry_meta": g["geometry_meta"],
                    "crop_meta": g["crop_meta"],
                }
            )

        issues = []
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
        write_json(preview_dir / "preview_manifest.json", {
            "case_id": case_id,
            "images": [
                {
                    "view_id": v["view_id"],
                    "image_path": v["image_path"],
                    "alpha_path": v["alpha_path"],
                    "fg_path": v["fg_path"],
                }
                for v in views
            ],
            "version": 1,
        })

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
                results.append({
                    "case_id": case_id,
                    "status": "ok",
                    "review_status": result["review_state"]["status"],
                })
            except Exception as exc:  # noqa: BLE001
                results.append({
                    "case_id": case_id,
                    "status": "error",
                    "error": str(exc),
                })

        return {
            "benchmark_file": str(benchmark_json),
            "results": results,
            "summary": {
                "total": len(results),
                "ok": sum(1 for x in results if x["status"] == "ok"),
                "error": sum(1 for x in results if x["status"] == "error"),
            },
        }
    """)


def build_run_full_case_pipeline() -> str:
    return d("""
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
    """)


def build_test_schema_validation() -> str:
    return d("""
    from pathlib import Path

    from libs.ir.validator import validate_json_file


    def test_example_evidence_pack_validates() -> None:
        root = Path(__file__).resolve().parents[2]
        validate_json_file(
            root / "schemas/examples/evidence_pack.example.json",
            root / "schemas/evidence_pack.schema.json",
        )
    """)


def build_test_pipeline_stub() -> str:
    return d("""
    import json
    from pathlib import Path

    from libs.config.settings import Settings
    from pipelines.run_full_case.pipeline import run_full_case


    def test_stub_pipeline_runs(tmp_path: Path) -> None:
        project_root = tmp_path
        datasets_root = project_root / "datasets"
        raw_dir = datasets_root / "raw" / "CASE_TEST_0001"
        raw_dir.mkdir(parents=True, exist_ok=True)

        case_meta = {
            "case_id": "CASE_TEST_0001",
            "panel_height": "3.2m",
            "needle_pitch_cm": 36,
            "has_hem": True,
            "views": [
                {"view_id": "view_panorama_01", "role": "PANORAMA", "filename": "panorama_01.jpg"},
                {"view_id": "view_core_01", "role": "CORE_DETAIL", "filename": "core_01.jpg"},
                {"view_id": "view_hem_01", "role": "HEM_DETAIL", "filename": "hem_01.jpg"},
            ],
            "linked_dst_path": "",
            "notes": "",
        }
        (raw_dir / "case_meta.json").write_text(json.dumps(case_meta, ensure_ascii=False, indent=2), encoding="utf-8")
        (raw_dir / "panorama_01.jpg").write_bytes(b"")
        (raw_dir / "core_01.jpg").write_bytes(b"")
        (raw_dir / "hem_01.jpg").write_bytes(b"")

        schemas_dir = project_root / "schemas"
        examples_dir = schemas_dir / "examples"
        schemas_dir.mkdir(parents=True, exist_ok=True)
        examples_dir.mkdir(parents=True, exist_ok=True)

        # Copy bootstrap-created schema files from repository source when test runs inside actual project.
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
        assert result["case_id"] == "CASE_TEST_0001"
        assert (datasets_root / "processed" / "CASE_TEST_0001" / "evidence_pack.json").exists()
        assert (datasets_root / "processed" / "CASE_TEST_0001" / "pattern_ir.v1.json").exists()
        assert (datasets_root / "processed" / "CASE_TEST_0001" / "semantic_ir.v1.json").exists()
        assert (datasets_root / "processed" / "CASE_TEST_0001" / "stitch_plan_ir.v1.json").exists()
    """)


def build_benchmark_readme() -> str:
    return d("""
    # Benchmark

    当前阶段仅服务 M0 / M1：
    - 仓库骨架验收
    - Evidence Pack 最小闭环
    - stub pipeline 基础回归

    后续会扩展为 perception / reconstruction / compiler 多层 benchmark。
    """)


def build_benchmark_json() -> dict:
    return {
        "cases": [
            {
                "case_id": "CASE_000001",
                "difficulty": "simple",
                "has_hem": True,
                "expected_input_completeness": "complete",
                "notes": "Bootstrap placeholder benchmark case."
            }
        ],
        "version": 1
    }


def build_case_meta() -> dict:
    return {
        "case_id": "CASE_000001",
        "panel_height": "3.2m",
        "needle_pitch_cm": 36,
        "has_hem": True,
        "views": [
            {"view_id": "view_panorama_01", "role": "PANORAMA", "filename": "panorama_01.jpg"},
            {"view_id": "view_core_01", "role": "CORE_DETAIL", "filename": "core_01.jpg"},
            {"view_id": "view_hem_01", "role": "HEM_DETAIL", "filename": "hem_01.jpg"},
        ],
        "linked_dst_path": "",
        "notes": "Placeholder bootstrap case. Replace images with real photos."
    }


def build_machine_profile_default() -> dict:
    return {
        "profile_id": "default.machine_profile",
        "machine_brand": "unknown",
        "machine_model": "unknown",
        "needle_pitch_cm": 36,
        "default_density": 0.4,
        "default_underlay_rules": {"type": "none"},
        "jump_trim_rules": {"type": "default"},
        "tie_in_out_rules": {"type": "default"},
        "max_stitch_constraints": {"max_stitch_length_mm": 12.0},
        "notes": "Default bootstrap profile.",
        "version": 1
    }


# -----------------------------
# Schema builders
# -----------------------------
def schema_dataset_case() -> dict:
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "object",
        "required": ["case_id", "panel_height", "needle_pitch_cm", "has_hem", "views", "version"],
        "properties": {
            "case_id": {"type": "string"},
            "panel_height": {"type": "string", "enum": ["2.8m", "3.2m", "3.4m"]},
            "needle_pitch_cm": {"type": "integer", "enum": [18, 36]},
            "has_hem": {"type": "boolean"},
            "views": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["view_id", "role", "filename"],
                    "properties": {
                        "view_id": {"type": "string"},
                        "role": {"type": "string", "enum": ["PANORAMA", "CORE_DETAIL", "HEM_DETAIL", "UNKNOWN"]},
                        "filename": {"type": "string"}
                    },
                    "additionalProperties": True
                }
            },
            "linked_dst_path": {"type": "string"},
            "notes": {"type": "string"},
            "version": {"type": "integer"}
        },
        "additionalProperties": True
    }


def schema_evidence_pack() -> dict:
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "object",
        "required": ["case_id", "input_params", "views", "preprocessing_summary", "issues", "version"],
        "properties": {
            "case_id": {"type": "string"},
            "input_params": {
                "type": "object",
                "required": ["panel_height", "needle_pitch_cm"],
                "properties": {
                    "panel_height": {"type": "string", "enum": ["2.8m", "3.2m", "3.4m"]},
                    "needle_pitch_cm": {"type": "integer", "enum": [18, 36]}
                },
                "additionalProperties": True
            },
            "views": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": [
                        "view_id", "role", "image_path", "alpha_path", "fg_path",
                        "quality_scores", "geometry_meta", "crop_meta"
                    ],
                    "properties": {
                        "view_id": {"type": "string"},
                        "role": {"type": "string", "enum": ["PANORAMA", "CORE_DETAIL", "HEM_DETAIL", "UNKNOWN"]},
                        "image_path": {"type": "string"},
                        "alpha_path": {"type": "string"},
                        "fg_path": {"type": "string"},
                        "quality_scores": {"type": "object"},
                        "geometry_meta": {"type": "object"},
                        "crop_meta": {"type": "object"}
                    },
                    "additionalProperties": True
                }
            },
            "preprocessing_summary": {"type": "object"},
            "issues": {"type": "array", "items": {"type": "string"}},
            "version": {"type": "integer"}
        },
        "additionalProperties": True
    }


def schema_pattern_ir() -> dict:
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "object",
        "required": [
            "case_id", "panel_spec", "repeat_hypotheses", "regions", "fragments",
            "instances", "canonical_panel", "uncertainty_map", "review_flags",
            "provenance", "version"
        ],
        "properties": {
            "case_id": {"type": "string"},
            "panel_spec": {
                "type": "object",
                "required": ["panel_height", "needle_pitch_cm", "candidate_repeat_widths"],
                "properties": {
                    "panel_height": {"type": "string"},
                    "needle_pitch_cm": {"type": "integer"},
                    "candidate_repeat_widths": {"type": "array", "items": {"type": "string"}}
                },
                "additionalProperties": True
            },
            "repeat_hypotheses": {"type": "array", "items": {"type": "object"}},
            "regions": {"type": "array", "items": {"type": "object"}},
            "fragments": {"type": "array", "items": {"type": "object"}},
            "instances": {"type": "array", "items": {"type": "object"}},
            "canonical_panel": {"type": "object"},
            "uncertainty_map": {"type": "array"},
            "review_flags": {"type": "array"},
            "provenance": {"type": "object"},
            "version": {"type": "integer"}
        },
        "additionalProperties": True
    }


def schema_review_state() -> dict:
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "object",
        "required": [
            "case_id", "status", "blocking_reasons", "confidence_summary",
            "required_actions", "assigned_to", "history", "version"
        ],
        "properties": {
            "case_id": {"type": "string"},
            "status": {
                "type": "string",
                "enum": [
                    "AUTO_PASS",
                    "USER_REVIEW",
                    "ENGINEER_REVIEW",
                    "APPROVED",
                    "REJECTED",
                    "NEED_MORE_INPUT"
                ]
            },
            "blocking_reasons": {"type": "array", "items": {"type": "string"}},
            "confidence_summary": {"type": "object"},
            "required_actions": {"type": "array", "items": {"type": "string"}},
            "assigned_to": {"type": "string"},
            "history": {"type": "array", "items": {"type": "object"}},
            "version": {"type": "integer"}
        },
        "additionalProperties": True
    }


def schema_semantic_ir() -> dict:
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "object",
        "required": ["case_id", "object_groups", "routing_hints", "global_policies", "provenance", "version"],
        "properties": {
            "case_id": {"type": "string"},
            "object_groups": {"type": "array", "items": {"type": "object"}},
            "routing_hints": {"type": "array"},
            "global_policies": {"type": "object"},
            "provenance": {"type": "object"},
            "version": {"type": "integer"}
        },
        "additionalProperties": True
    }


def schema_stitch_plan_ir() -> dict:
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "object",
        "required": [
            "case_id", "machine_profile_ref", "objects", "route_order",
            "estimated_metrics", "validation_flags", "version"
        ],
        "properties": {
            "case_id": {"type": "string"},
            "machine_profile_ref": {"type": "string"},
            "objects": {"type": "array", "items": {"type": "object"}},
            "route_order": {"type": "array", "items": {"type": "string"}},
            "estimated_metrics": {"type": "object"},
            "validation_flags": {"type": "array"},
            "version": {"type": "integer"}
        },
        "additionalProperties": True
    }


def schema_machine_profile() -> dict:
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "object",
        "required": [
            "profile_id", "machine_brand", "machine_model", "needle_pitch_cm",
            "default_density", "default_underlay_rules", "jump_trim_rules",
            "tie_in_out_rules", "max_stitch_constraints", "notes", "version"
        ],
        "properties": {
            "profile_id": {"type": "string"},
            "machine_brand": {"type": "string"},
            "machine_model": {"type": "string"},
            "needle_pitch_cm": {"type": "integer"},
            "default_density": {"type": "number"},
            "default_underlay_rules": {"type": "object"},
            "jump_trim_rules": {"type": "object"},
            "tie_in_out_rules": {"type": "object"},
            "max_stitch_constraints": {"type": "object"},
            "notes": {"type": "string"},
            "version": {"type": "integer"}
        },
        "additionalProperties": True
    }


def example_dataset_case() -> dict:
    data = build_case_meta()
    data["version"] = 1
    return data


def example_evidence_pack() -> dict:
    return {
        "case_id": "CASE_000001",
        "input_params": {
            "panel_height": "3.2m",
            "needle_pitch_cm": 36
        },
        "views": [
            {
                "view_id": "view_panorama_01",
                "role": "PANORAMA",
                "image_path": "datasets/raw/CASE_000001/panorama_01.jpg",
                "alpha_path": "datasets/processed/CASE_000001/preprocessing/panorama_01.alpha.jpg",
                "fg_path": "datasets/processed/CASE_000001/preprocessing/panorama_01.fg.jpg",
                "quality_scores": {"foreground_available": 1.0, "alpha_available": 1.0},
                "geometry_meta": {"rotation_deg": 0.0},
                "crop_meta": {"bbox_norm": [0.0, 0.0, 1.0, 1.0]}
            }
        ],
        "preprocessing_summary": {"backend": "stub_copy", "issues": [], "view_count": 1},
        "issues": [],
        "version": 1
    }


def example_pattern_ir() -> dict:
    return {
        "case_id": "CASE_000001",
        "panel_spec": {
            "panel_height": "3.2m",
            "needle_pitch_cm": 36,
            "candidate_repeat_widths": ["P_DIV_3", "P_DIV_2", "P", "P_X2", "P_X3"]
        },
        "repeat_hypotheses": [
            {
                "width_type": "P",
                "score_total": 0.5,
                "score_breakdown": {"stub": 0.5},
                "supporting_views": ["view_panorama_01"]
            }
        ],
        "regions": [
            {
                "region_id": "region_body_001",
                "region_type": "BODY",
                "boundary": {"type": "bbox", "points": [[0.0, 0.0], [1.0, 1.0]]},
                "confidence": 0.5
            }
        ],
        "fragments": [
            {
                "fragment_id": "frag_001",
                "source_view_ids": ["view_panorama_01"],
                "contour": [[0.1, 0.1], [0.2, 0.2]],
                "feature_summary": {"stub": True},
                "confidence": 0.5
            }
        ],
        "instances": [
            {
                "instance_id": "inst_001",
                "member_fragment_ids": ["frag_001"],
                "transform_to_canonical": {"type": "identity", "params": {}},
                "confidence": 0.5
            }
        ],
        "canonical_panel": {
            "panel_bbox": [0.0, 0.0, 1.0, 1.0],
            "panel_boundary": [[0.0, 0.0], [1.0, 1.0]],
            "anchor_points": [],
            "motif_groups": []
        },
        "uncertainty_map": [],
        "review_flags": [],
        "provenance": {"source": "stub"},
        "version": 1
    }


def example_review_state() -> dict:
    return {
        "case_id": "CASE_000001",
        "status": "USER_REVIEW",
        "blocking_reasons": [],
        "confidence_summary": {"overall": 0.8},
        "required_actions": ["人工确认当前结果"],
        "assigned_to": "",
        "history": [{"event": "review_initialized", "status": "USER_REVIEW"}],
        "version": 1
    }


def example_semantic_ir() -> dict:
    return {
        "case_id": "CASE_000001",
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
                "compensation_policy": {"type": "default"}
            }
        ],
        "routing_hints": [],
        "global_policies": {"fill_priority": "default"},
        "provenance": {"source": "stub"},
        "version": 1
    }


def example_stitch_plan_ir() -> dict:
    return {
        "case_id": "CASE_000001",
        "machine_profile_ref": "default.machine_profile",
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
                "trim_policy": {"type": "default"}
            }
        ],
        "route_order": ["obj_001"],
        "estimated_metrics": {"estimated_stitch_count": 10},
        "validation_flags": [],
        "version": 1
    }


# -----------------------------
# Bootstrap
# -----------------------------
def bootstrap(project_root: Path, project_name: str) -> None:
    ensure_dir(project_root)

    # Directories
    dirs = [
        "docs/product",
        "docs/architecture",
        "docs/engineering",
        "docs/algorithms",
        "schemas/examples",
        "configs/app",
        "configs/models",
        "configs/thresholds",
        "configs/machine_profiles",
        "apps",
        "apps/cli",
        "apps/api",
        "services",
        "services/intake_service",
        "services/preprocessing_service",
        "services/geometry_service",
        "services/review_service",
        "services/semantic_service",
        "services/compiler_service",
        "services/export_service",
        "libs",
        "libs/config",
        "libs/logging",
        "libs/ir",
        "libs/exceptions",
        "libs/utils",
        "pipelines",
        "pipelines/run_full_case",
        "pipelines/build_evidence_pack",
        "datasets/raw/CASE_000001",
        "datasets/processed",
        "datasets/annotations",
        "datasets/benchmark",
        "evaluations/perception",
        "tests/unit",
        "tests/regression",
        "tests/fixtures",
        "experiments",
        "legacy_refs",
    ]
    for rel in dirs:
        ensure_dir(project_root / rel)

    # Keep empty dirs visible in git
    for rel in [
        "datasets/processed/.gitkeep",
        "datasets/annotations/.gitkeep",
        "evaluations/perception/.gitkeep",
        "tests/fixtures/.gitkeep",
        "apps/api/.gitkeep",
        "configs/app/.gitkeep",
        "configs/models/.gitkeep",
        "configs/thresholds/.gitkeep",
    ]:
        write_text_if_missing(project_root / rel, "")

    # Text files
    text_files = {
        "README.md": build_readme(project_name),
        "pyproject.toml": build_pyproject_toml(project_name),
        ".env.example": build_env_example(),
        ".gitignore": build_gitignore(),
        "Makefile": build_makefile(),
        "docs/product/platform_prd.md": build_platform_prd(),
        "docs/architecture/module_boundaries.md": build_module_boundaries(),
        "docs/architecture/runtime_data_flow.md": build_runtime_data_flow(),
        "docs/architecture/ir_design.md": build_ir_design(),
        "docs/engineering/repo_convention.md": build_repo_convention(),
        "docs/engineering/dataset_convention.md": build_dataset_convention(),
        "docs/engineering/roadmap_v1.md": build_roadmap_v1(),
        "docs/engineering/execution_plan_m0_m1.md": build_execution_plan(),
        "docs/algorithms/README.md": build_algorithms_readme(),
        "experiments/README.md": build_experiments_readme(),
        "legacy_refs/README.md": build_legacy_refs_readme(),
        "apps/__init__.py": build_apps_init(),
        "apps/cli/__init__.py": build_apps_init(),
        "services/__init__.py": build_apps_init(),
        "services/intake_service/__init__.py": build_apps_init(),
        "services/preprocessing_service/__init__.py": build_apps_init(),
        "services/geometry_service/__init__.py": build_apps_init(),
        "services/review_service/__init__.py": build_apps_init(),
        "services/semantic_service/__init__.py": build_apps_init(),
        "services/compiler_service/__init__.py": build_apps_init(),
        "services/export_service/__init__.py": build_apps_init(),
        "libs/__init__.py": build_apps_init(),
        "libs/config/__init__.py": build_apps_init(),
        "libs/logging/__init__.py": build_apps_init(),
        "libs/ir/__init__.py": build_apps_init(),
        "libs/exceptions/__init__.py": build_apps_init(),
        "libs/utils/__init__.py": build_apps_init(),
        "pipelines/__init__.py": build_apps_init(),
        "pipelines/run_full_case/__init__.py": build_apps_init(),
        "pipelines/build_evidence_pack/__init__.py": build_apps_init(),
        "apps/cli/main.py": build_cli_main(),
        "libs/config/settings.py": build_settings_py(),
        "libs/logging/logger.py": build_logger_py(),
        "libs/ir/io.py": build_io_py(),
        "libs/ir/validator.py": build_validator_py(),
        "libs/exceptions/errors.py": build_errors_py(),
        "libs/utils/paths.py": build_paths_py(),
        "services/intake_service/service.py": build_intake_service(),
        "services/preprocessing_service/service.py": build_preprocessing_service(),
        "services/geometry_service/service.py": build_geometry_service(),
        "services/review_service/service.py": build_review_service(),
        "services/semantic_service/service.py": build_semantic_service(),
        "services/compiler_service/service.py": build_compiler_service(),
        "services/export_service/service.py": build_export_service(),
        "pipelines/build_evidence_pack/pipeline.py": build_build_evidence_pack_pipeline(),
        "pipelines/run_full_case/pipeline.py": build_run_full_case_pipeline(),
        "tests/unit/test_schema_validation.py": build_test_schema_validation(),
        "tests/regression/test_pipeline_stub.py": build_test_pipeline_stub(),
        "datasets/benchmark/README.md": build_benchmark_readme(),
    }
    for rel, content in text_files.items():
        write_text_if_missing(project_root / rel, content)

    # JSON Schemas
    schema_files = {
        "schemas/dataset_case.schema.json": schema_dataset_case(),
        "schemas/evidence_pack.schema.json": schema_evidence_pack(),
        "schemas/pattern_ir.schema.json": schema_pattern_ir(),
        "schemas/review_state.schema.json": schema_review_state(),
        "schemas/semantic_ir.schema.json": schema_semantic_ir(),
        "schemas/stitch_plan_ir.schema.json": schema_stitch_plan_ir(),
        "schemas/machine_profile.schema.json": schema_machine_profile(),
    }
    for rel, obj in schema_files.items():
        write_json_if_missing(project_root / rel, obj)

    # JSON examples
    example_files = {
        "schemas/examples/dataset_case.example.json": example_dataset_case(),
        "schemas/examples/evidence_pack.example.json": example_evidence_pack(),
        "schemas/examples/pattern_ir.example.json": example_pattern_ir(),
        "schemas/examples/review_state.example.json": example_review_state(),
        "schemas/examples/semantic_ir.example.json": example_semantic_ir(),
        "schemas/examples/stitch_plan_ir.example.json": example_stitch_plan_ir(),
        "schemas/examples/machine_profile.example.json": build_machine_profile_default(),
        "configs/machine_profiles/default.machine_profile.json": build_machine_profile_default(),
        "datasets/benchmark/m0_m1_minimal_cases.json": build_benchmark_json(),
        "datasets/raw/CASE_000001/case_meta.json": build_case_meta(),
    }
    for rel, obj in example_files.items():
        write_json_if_missing(project_root / rel, obj)

    # Placeholder images
    write_placeholder_jpg_if_missing(project_root / "datasets/raw/CASE_000001/panorama_01.jpg")
    write_placeholder_jpg_if_missing(project_root / "datasets/raw/CASE_000001/core_01.jpg")
    write_placeholder_jpg_if_missing(project_root / "datasets/raw/CASE_000001/hem_01.jpg")

    log("")
    log("Bootstrap completed.")
    log(f"Project root: {project_root}")
    log("")
    log("Next steps:")
    log("1) cd pattern2dst")
    log('2) python -m venv .venv')
    log('3) .venv\\\\Scripts\\\\activate   (Windows)')
    log('4) pip install -e ".[dev]"')
    log('5) python -m apps.cli.main validate-schema --schema schemas/evidence_pack.schema.json --json-file schemas/examples/evidence_pack.example.json')
    log('6) python -m apps.cli.main run-stub-pipeline --case-id CASE_000001')


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Bootstrap pattern2dst skeleton.")
    parser.add_argument("--project-name", default=PROJECT_NAME_DEFAULT, help="Project directory name.")
    parser.add_argument("--root", default=".", help="Parent directory where project folder will be created.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = Path(args.root).resolve()
    project_root = root / args.project_name
    bootstrap(project_root, args.project_name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())