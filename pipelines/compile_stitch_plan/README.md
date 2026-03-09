# pipeline: compile_stitch_plan

## 职责

从 Semantic IR 编译 Stitch Plan（调用 compiler_service）。

## 约束

只编排与 checkpoint。

## 输入/输出

- **输入**：semantic_ir、machine profile、可选参数。
- **输出**：stitch_plan_ir、checkpoint。
