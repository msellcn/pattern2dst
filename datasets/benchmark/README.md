# datasets/benchmark

## 职责

评测用基准集：固定 case 列表、真值、协议见 `docs/evaluation/benchmark_protocol.md`。

## 当前基准集

- `m0_m1_minimal_cases.json`：M0/M1 旧基准
- `m1_5_smoke.json`：M1.5 快速回归，小集合
- `m1_5_special.json`：M1.5 历史异常 case
- `m1_5_full.json`：M1.5 全量回归

## 约束

- 不随意增删，变更须与评测协议同步。
- 改公共 preprocessing 逻辑先跑 smoke。
- 修历史 bug 先跑 special。
- 阶段验收再跑 full。

## 输入/输出

- **输入**：筛选后的 case、真值、协议版本。
- **输出**：被 evaluations 使用的基准数据。
