# tools/migration_tools

## 职责

schema/数据迁移脚本，与 `docs/engineering/migration_strategy.md` 一致。

## 约束

版本与迁移映射可追溯，支持干跑与回滚策略。

## 输入/输出

- **输入**：旧版数据、迁移映射、目标版本。
- **输出**：迁移后数据、日志、报告。
