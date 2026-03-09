# experiments/

## 职责

- 承载**探索性算法**，与主流程隔离。
- 实验成功后再迁入 `libs` / `services`，未进入生产主链的代码不得作为正式依赖。

## 原则

- **不**被 apps/pipelines 直接依赖。
- **可**依赖 libs/services，但主链不依赖 experiments。

## 子目录

| 目录 | 用途 |
|------|------|
| `perception/` | 感知相关实验 |
| `reconstruction/` | 重建相关实验 |
| `compiler/` | 编译相关实验 |
| `retrieval/` | 检索相关实验 |

## 输入/输出

- **输入**：数据、配置、脚本参数。
- **输出**：结果、日志、论文/报告用图；成熟后迁出到 libs/services。
