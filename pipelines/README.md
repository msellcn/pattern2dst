# pipelines/

## 职责

- 把多个 **service** 串成稳定的处理链。
- 适合离线批跑、回归评测、队列任务处理。

## 原则

- **pipeline 只负责编排与 checkpoint**。
- **核心逻辑仍在 service / libs**，pipeline 不重复实现业务。

## 子目录

| 目录 | 用途 |
|------|------|
| `build_evidence_pack/` | 构建证据包 |
| `infer_pattern_ir/` | 推断 Pattern IR |
| `run_user_review/` | 用户审核流程 |
| `run_engineer_review/` | 工程师审核流程 |
| `derive_semantic_ir/` | 派生 Semantic IR |
| `compile_stitch_plan/` | 编译 Stitch Plan |
| `export_dst/` | 导出 DST |
| `run_full_case/` | 单 case 全链路 |

## 输入/输出

- **输入**：case_id、步骤参数、checkpoint 路径等。
- **输出**：流水线结果、中间 checkpoint、状态更新。
