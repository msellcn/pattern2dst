# pipeline: run_engineer_review

## 职责

运行工程师审核流程：高级编辑、round-trip、发布。

## 约束

只编排与 checkpoint。

## 输入/输出

- **输入**：case_id、工程师操作、可选外部回写。
- **输出**：更新后状态、IR、checkpoint。
