# datasets/

## 职责

- **数据资产管理**：统一 case id、视图角色、标签、真值、生成物。
- 保证样本可追溯、可评测、可复现。

## 约束

- **不允许**“随便丢几张图然后靠文件名猜语义”。
- **所有样本必须可追溯到 case 元数据**（见 `schemas/dataset_case.schema.json`）。

## 子目录

| 目录 | 用途 |
|------|------|
| `raw/` | 原始上传与未加工数据 |
| `processed/` | 预处理与几何归一化后的数据 |
| `benchmark/` | 评测用基准集 |
| `synthetic/` | 合成/仿真数据 |
| `annotations/` | 人工标注与真值 |
| `pairs_photo_dst/` | 照片–DST 配对数据 |

## 输入/输出

- **输入**：上传文件、标注结果、生成物。
- **输出**：按 case 组织的目录与元数据，供 pipelines 与 evaluations 使用。
