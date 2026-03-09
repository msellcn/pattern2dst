# legacy_refs/

## 职责

- 保存**旧项目映射、迁移决策、弃用记录**。
- 让旧资产可查，但不污染新主干；新开发以本仓库为主。

## 约束

- 仅作参考与迁移依据，不作为运行时依赖。
- 新逻辑不依赖 legacy_refs 内代码或路径。

## 文件说明

| 文件 | 内容 |
|------|------|
| `finddst_mapping.md` | finddst 项目映射 |
| `makedst_mapping.md` | makedst 项目映射 |
| `legacy_code_index.md` | 旧代码索引 |
| `legacy_dataset_map.md` | 旧数据集映射 |
| `migration_decisions.md` | 迁移决策记录 |

## 输入/输出

- **输入**：旧项目结构、迁移结论。
- **输出**：可被查阅的映射与决策文档。
