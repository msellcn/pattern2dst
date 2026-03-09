# configs/environments/

## 职责

多环境配置（dev / staging / prod），覆盖端点、资源、开关等。

## 约束

- 与 `configs/app` 配合，不包含密钥原文。

## 输入/输出

- **输入**：环境差异、部署需求。
- **输出**：按环境加载的配置。
