# tests/integration

## 职责

集成测试：多 service、pipeline、API 协作。

## 约束

可依赖测试用 DB/存储或 in-memory，不依赖生产数据。

## 输入/输出

- **输入**：fixtures、启动的 service/pipeline。
- **输出**：端到端断言结果。
