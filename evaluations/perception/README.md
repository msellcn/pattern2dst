# evaluations/perception

## 职责

感知层评测：预处理、几何归一化等，指标见 `docs/evaluation/metrics_perception.md`。

## 约束

不修改主服务代码，只读输出与真值。

## 输入/输出

- **输入**：benchmark case、预处理/几何输出、真值。
- **输出**：指标、报告。
