# pipeline: build_evidence_pack

## 职责

串联 intake、preprocessing、geometry 等，构建证据包。

## 约束

只编排与 checkpoint，核心逻辑在 services。

## 输入/输出

- **输入**：原始上传、参数。
- **输出**：evidence pack、checkpoint。
