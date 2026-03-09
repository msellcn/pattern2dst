# pattern2dst

绣花图样到 DST 的完整流水线：从用户上传图片到可上机 DST 导出。

## 仓库结构概览

| 目录 | 职责 |
|------|------|
| `docs/` | 产品、架构、算法、编译、工程、评测文档 |
| `schemas/` | 核心 JSON/IR 的正式契约 |
| `configs/` | 非代码参数（模型、阈值、机型、环境） |
| `apps/` | 运行入口（API、Worker、Web、CLI） |
| `services/` | 系统边界级业务能力 |
| `libs/` | 无状态可复用底层能力 |
| `pipelines/` | 多 service 串联的稳定处理链 |
| `datasets/` | 数据资产管理 |
| `evaluations/` | 分层评测体系 |
| `experiments/` | 探索性算法（与主流程隔离） |
| `tools/` | 数据集、可视化、迁移、回填、调试工具 |
| `tests/` | 单元 / 集成 / 回归测试与固件 |
| `legacy_refs/` | 旧项目映射与迁移决策记录 |

## 约束

- 核心业务逻辑在 `services` / `libs`，`apps` 仅负责启动与编排。
- 阈值与启发式不得硬编码，须经 `configs` 管理。
- 所有 IR 须有 `schemas/` 内对应 schema，版本变更须带迁移策略。

## 快速开始

见各子目录 README 及 `docs/engineering/repo_convention.md`。
