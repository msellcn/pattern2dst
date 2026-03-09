# pipeline: export_dst

## 职责

从 Stitch Plan 导出 DST 与预览（调用 export_service）。

## 约束

只编排与 checkpoint。

## 输入/输出

- **输入**：stitch_plan_ir、输出路径、格式选项。
- **输出**：DST 文件、预览图等。
