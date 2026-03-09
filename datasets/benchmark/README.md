# datasets/benchmark

## 职责

评测用基准集：固定 case 列表、真值、协议见 `docs/evaluation/benchmark_protocol.md`。

## 约束

不随意增删，变更须与评测协议同步。

## 输入/输出

- **输入**：筛选后的 case、真值、协议版本。
- **输出**：被 evaluations 使用的基准数据。
