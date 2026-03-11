# preprocessing_service

## 职责

- 优先消费 raw 中已有的 `*_rmbg.png`。
- 在配置允许时调用本地 RMBG backend。
- 统一生成 `mask.png` / `fg.png` / `preprocessing_summary.json`。
- 输出质量分数与失败原因。

## 输入

- 原图
- 可选 `*_rmbg.png`
- preprocessing backend 配置

## 输出

- `*.mask.png`
- `*.fg.png`
- `preprocessing_summary.json`

## 不负责

- 不负责几何归一化。
- 不负责 hem 判定。
- 不负责 benchmark 调度。
