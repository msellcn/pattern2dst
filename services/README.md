# services/

## 职责

- **系统边界级能力**：一个 service 对应一个清晰业务责任。
- 被 `apps` 与 `pipelines` 调用，内部可调用 `libs` 与其它 services。

## 约束

- 不直接写 HTTP/页面细节（由 apps 负责）；不实现通用无状态算法（由 libs 负责）。
- 输入输出尽量使用 `schemas/` 定义的契约。

## 子目录与职责概要

| 目录 | 职责 |
|------|------|
| `intake_service` | 输入校验、角色识别、样本建档 |
| `preprocessing_service` | 背景去除、alpha 修复、清洗 |
| `geometry_service` | 透视、尺度、垂直结构归一化 |
| `repeat_service` | 离散周期候选生成与打分 |
| `reconstruction_service` | fragment→instance→panel 共识重建 |
| `editor_service` | 用户/工程师对 IR 的修改接口 |
| `review_service` | 状态机与审核流转 |
| `retrieval_service` | 后续方案 B 接入点 |
| `semantic_service` | Pattern IR → Embroidery Semantic IR |
| `compiler_service` | Semantic IR → Stitch Plan IR |
| `export_service` | DST/SVG/预览导出 |

## 输入/输出

各 service 的详细输入输出见其目录下 README。
