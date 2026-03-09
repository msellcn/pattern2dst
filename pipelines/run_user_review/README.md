# pipeline: run_user_review

## 职责

运行用户审核流程：状态机、editor、review 协作。

## 约束

只编排与 checkpoint。

## 输入/输出

- **输入**：case_id、审核动作、可选 patch。
- **输出**：更新后状态、IR、checkpoint。
