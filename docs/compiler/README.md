# docs/compiler/

## 职责

- 定义绣花语义 IR、 stitch 计划 IR、机型 profile、DST 导出规则。
- 为 `compiler_service`、`export_service` 与 `schemas/` 提供规格。

## 约束

- 编译规则变更先在此落稿，并同步 schema 与迁移策略。

## 文件说明

| 文件 | 内容 |
|------|------|
| `semantic_ir.md` | Embroidery Semantic IR 语义与工艺共识 |
| `stitch_plan_ir.md` | Stitch Plan IR 与机器无关针序 |
| `machine_profile.md` | 机型 profile 与约束 |
| `dst_export.md` | DST 导出格式与兼容性 |

## 输入/输出

- **输入**：工艺需求、机型约束、导出格式规范。
- **输出**：编译与导出规格文档。
