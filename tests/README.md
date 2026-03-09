# tests/

## 职责

- 单元测试、集成测试、回归测试及固件、golden 文件。
- 与 `docs/engineering/testing_strategy.md` 一致。

## 约束

- 不依赖未纳入版本控制的大文件（大 fixture 可外挂或按文档说明下载）。
- 评测逻辑放 `evaluations/`，此处为“代码正确性”与“回归行为”。

## 子目录

| 目录 | 用途 |
|------|------|
| `unit/` | 单元测试（libs、纯函数、单 service 逻辑） |
| `integration/` | 集成测试（多 service、pipeline、API） |
| `regression/` | 回归测试与基线 |
| `fixtures/` | 测试用固件（小文件、mock 数据） |
| `golden/` | Golden 输出与比对 |

## 输入/输出

- **输入**：fixtures、mock、环境变量。
- **输出**：断言通过/失败、覆盖率报告。
