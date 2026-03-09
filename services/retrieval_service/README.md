# retrieval_service

## 职责

- 后续方案 B 接入点：基于检索的 prior 或替代路径。
- 与主流程（repeat + reconstruction）可并列或互补。

## 约束

- 与主流水线解耦，通过明确接口接入。

## 输入/输出

- **输入**：case 特征、查询条件、配置。
- **输出**：检索结果、prior 或建议（依设计而定）。
