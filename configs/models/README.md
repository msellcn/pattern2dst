# configs/models/

## 职责

模型选择与推理相关配置（如 BRIA-RMBG 端点、模型版本等）。

## 约束

- 与 `configs/thresholds` 分离：此处管“用哪个模型”，阈值在 `thresholds/`。

## 输入/输出

- **输入**：模型清单、推理服务端点。
- **输出**：被 `preprocessing_service` 等使用的模型配置。
