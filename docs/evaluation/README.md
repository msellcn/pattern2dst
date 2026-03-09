# docs/evaluation/

## 职责

- 评测协议、感知/重建/编译指标定义、验收门禁。
- 为 `evaluations/` 与 CI 提供指标与通过标准。

## 约束

- 指标变更须在此文档化，并与评测代码一致。

## 文件说明

| 文件 | 内容 |
|------|------|
| `benchmark_protocol.md` | 评测协议与数据集使用方式 |
| `metrics_perception.md` | 感知层指标 |
| `metrics_reconstruction.md` | 重建层指标 |
| `metrics_compiler.md` | 编译层指标 |
| `acceptance_gates.md` | 验收门禁与发布条件 |

## 输入/输出

- **输入**：业务验收需求、现有指标、回归基线。
- **输出**：评测规范与门禁定义。
