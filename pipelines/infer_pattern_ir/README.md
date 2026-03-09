# pipeline: infer_pattern_ir

## 职责

串联 repeat、reconstruction 等，推断 Pattern IR。

## 约束

只编排与 checkpoint。

## 输入/输出

- **输入**：evidence pack、用户/配置参数。
- **输出**：pattern_ir、checkpoint。
