# tools/dataset_tools

## 职责

数据集构建、校验、格式转换，保证 case 元数据与目录规范。

## 约束

写入 datasets 时须符合 `schemas/dataset_case.schema.json` 及目录约定。

## 输入/输出

- **输入**：原始文件、清单、配置。
- **输出**：符合规范的 dataset 目录与元数据。
