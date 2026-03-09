# apps/web_engineer/

## 职责

工程师后台 Web 入口：高级编辑、round-trip、发布与调试视图。

## 约束

- 与 web_user 分离权限与入口，通过 API 调用 editor/review 等 service。

## 输入/输出

- **输入**：工程师操作、case 选择。
- **输出**：后台页面与操作结果；核心逻辑在 services。
