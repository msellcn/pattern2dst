# apps/cli/

## 职责

命令行工具入口：单 case 跑链、批处理、评测、迁移等。

## 当前命令

- `validate-schema`
- `run-stub-pipeline`
- `run-m0-m1-benchmark`
- `run-m1-5-benchmark`

## 约束

- 调用 pipelines/services/libs，不重复实现业务逻辑。

## 输入/输出

- **输入**：命令行参数、配置文件、本地路径。
- **输出**：控制台输出、生成文件；业务在 pipelines/services。
