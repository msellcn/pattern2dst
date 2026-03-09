# evaluations/

## 职责

- **独立于主流程存在的评测体系**。
- 对 perception / reconstruction / compiler / end2end 分层验收。
- 每个关键模块可单测、可集测、可回归。

## 原则

- **评测代码不能埋在主服务里**，保持独立脚本或包。
- 指标定义见 `docs/evaluation/`，通过门禁见 `acceptance_gates.md`。

## 子目录

| 目录 | 用途 |
|------|------|
| `perception/` | 感知层评测（预处理、几何等） |
| `repeat/` | 周期假设与 repeat 评测 |
| `reconstruction/` | 重建质量评测 |
| `semantic/` | 语义 IR 评测 |
| `compiler/` | 编译与 Stitch Plan 评测 |
| `end2end/` | 端到端 DST 评测 |

## 输入/输出

- **输入**：benchmark 数据、模型/服务输出、真值。
- **输出**：指标报告、通过/失败、可选可视化。
