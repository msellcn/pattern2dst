# pipeline: derive_semantic_ir

## 职责

从 Pattern IR 派生 Semantic IR（调用 semantic_service）。

## 约束

只编排与 checkpoint。

## 输入/输出

- **输入**：pattern_ir、可选参数。
- **输出**：semantic_ir、checkpoint。
