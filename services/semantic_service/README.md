# semantic_service

## 职责

- 从 Pattern IR 派生 Embroidery Semantic IR。
- 落工艺共识，而非直接算 stitch 点。

## 输出对象示例

- `RUN`
- `SATIN`
- `FILL`
- `RADIAL_FILL`
- `BORDER`

## 输入/输出

- **输入**：`pattern_ir`（符合 schema）。
- **输出**：Embroidery Semantic IR（符合 `schemas/semantic_ir.schema.json`）。
