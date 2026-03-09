# compiler_service

## 职责

- 将 Embroidery Semantic IR 编译为 Stitch Plan IR。
- 应用 machine profile。

## 输出

- `stitch_plan_ir.v1.json`

## 验证项

- route 是否连贯
- trims/jumps 是否异常
- 密度、针长、补偿是否越界

## 输入/输出

- **输入**：Semantic IR、machine profile、可选参数。
- **输出**：Stitch Plan IR（符合 schema）。
