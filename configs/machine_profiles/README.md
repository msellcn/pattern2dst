# configs/machine_profiles/

## 职责

机型 profile 文件或索引，供 compiler/export 使用。

## 约束

- 须符合 `schemas/machine_profile.schema.json`。

## 输入/输出

- **输入**：机型规格、工艺约束。
- **输出**：`compiler_service` / `export_service` 可加载的 profile。
