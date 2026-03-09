# docs/algorithms/

## 职责

- 记录各算法模块的设计：预处理、几何归一化、周期假设、下摆假设、片段重建、检索先验等。
- 为 `libs/` 与 `services/` 实现提供算法规格。

## 约束

- 新算法设计先在此落稿，验证后再迁入 `libs`/`services` 或 `experiments`。

## 文件说明

| 文件 | 内容 |
|------|------|
| `preprocessing.md` | 背景去除、alpha 修复、清洗 |
| `geometry_normalization.md` | 透视、尺度、垂直结构归一化 |
| `repeat_hypothesis_engine.md` | 离散周期候选与评分 |
| `hem_band_hypothesis.md` | 下摆带状假设 |
| `fragment_instance_reconstruction.md` | fragment→instance→panel 共识重建 |
| `retrieval_prior_plan.md` | 检索先验（方案 B） |

## 输入/输出

- **输入**：问题定义、数据形态、评估指标。
- **输出**：算法设计文档，指导实现与评测。
