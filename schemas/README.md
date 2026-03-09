# schemas/

## 职责

- 存放所有核心 JSON / 消息体 / 中间文件的**正式契约定义**。
- 作为跨服务协作、版本控制与回归测试的基础。

## 约束

- **所有 IR 必须有 schema**。
- **所有版本变更必须带版本号与迁移策略**（见 `docs/engineering/migration_strategy.md`）。

## 文件说明

| 文件 | 用途 |
|------|------|
| `evidence_pack.schema.json` | 证据包结构 |
| `pattern_ir.schema.json` | Pattern IR |
| `semantic_ir.schema.json` | Embroidery Semantic IR |
| `stitch_plan_ir.schema.json` | Stitch Plan IR |
| `machine_profile.schema.json` | 机型 profile |
| `review_state.schema.json` | 审核状态 |
| `dataset_case.schema.json` | 数据集 case 元数据 |
| `migration_map.schema.json` | 迁移映射 |

## 输入/输出

- **输入**：IR 与数据结构设计（来自 `docs/architecture`、`docs/compiler`）。
- **输出**：JSON Schema 文件，供校验、生成类型与回归测试使用。
