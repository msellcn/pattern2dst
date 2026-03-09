# pipeline: run_full_case

## 职责

单 case 全链路：从证据包到 DST 导出（或到指定步骤）。

## 约束

只编排与 checkpoint，可配置断点与跳过步骤。

## 输入/输出

- **输入**：case_id、步骤范围、参数。
- **输出**：各阶段产物、最终 DST、checkpoint。
