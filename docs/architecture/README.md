# docs/architecture/

## 职责

- 描述系统整体架构、模块边界、运行时数据流、状态机与 IR 设计。
- 为 `services`、`libs`、`pipelines` 划分提供依据。

## 约束

- 架构变更须在此更新并保持与代码一致。

## 文件说明

| 文件 | 内容 |
|------|------|
| `system_overview.md` | 系统概览与顶层架构 |
| `module_boundaries.md` | 模块边界与依赖关系 |
| `runtime_data_flow.md` | 运行时数据流 |
| `state_machine.md` | case 状态机与审核流转 |
| `ir_design.md` | 各层 IR 设计原则与版本策略 |

## 输入/输出

- **输入**：产品需求、技术约束、现有模块划分。
- **输出**：架构文档，指导实现与重构。
