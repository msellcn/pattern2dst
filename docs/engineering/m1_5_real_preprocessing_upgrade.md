# M1.5 详细开发步骤与技术设计文档

## 0. 文档定位

本文定义 `pattern2dst` 在 **M1 与 M2 之间** 必须插入的过渡阶段：

> **M1.5：Real Preprocessing Upgrade**

它的目标不是新增业务能力，而是把当前 **仅用于打通链路的 stub preprocessing** 升级为 **可作为 M2 输入基础的真实 preprocessing 能力**。

如果这一步不做，M2 的 repeat / hem / Pattern IR 将建立在不可信的 `fg/alpha` 之上，后续所有结论都会被污染。

---

# 1. 为什么必须有 M1.5

## 1.1 当前 M0 / M1 已完成什么

当前已经完成：

* 仓库骨架
* CLI / benchmark runner
* intake → preprocessing → geometry → evidence_pack 主链
* review_state
* stub pattern_ir / semantic_ir / stitch_plan_ir
* benchmark 可批跑，且当前返回 `ok`

这说明：

> **系统结构成立了。**

但这不等于：

> **preprocessing 内容已经真实可信。**

---

## 1.2 当前 preprocessing 的根本问题

你已经观察到：

* 很多 `*.alpha.jpg` / `*.fg.jpg` 只有几百字节
* 某些 case 在生成 `*.alpha.jpg` 时出现 Windows 下的 `Errno 22`
* 输出格式是 `.alpha.jpg`，这本身就不适合作为 mask 存储格式

这说明当前 preprocessing 至少存在以下问题：

### A. 产物语义不可信

有些是占位文件，有些是 stub 复制物，不是“真实前景提取结果”。

### B. 输出格式设计错误

mask / alpha 不应存为 JPEG。

### C. 数据来源未分层

当前 raw 目录里既有原图，也可能有 `*_rmbg.png`，但 pipeline 对“已有 preprocessing 结果”和“需要实时推理的原图”没有明确分流策略。

### D. M2 的输入基础不成立

M2 依赖：

* alpha periodicity
* fg edge periodicity
* band density
* contour hemness

这些都建立在 **真实 mask / fg** 之上。

---

## 1.3 M1.5 的一句话目标

> **把 preprocessing 从“能跑通”升级为“可作为 M2 真实输入”的能力。**

---

# 2. M1.5 的范围与非范围

## 2.1 范围

M1.5 只做 preprocessing 层的真实化升级，具体包括：

1. 明确 preprocessing 输入来源
2. 明确 preprocessing 输出格式
3. 优先复用 raw 中已有的 `*_rmbg.png`
4. 对没有 `*_rmbg.png` 的 case 支持真实 RMBG 推理
5. 输出真实 `mask.png` / `fg.png`
6. 更新 Evidence Pack 让其引用真实 preprocessing 结果
7. 批量重建 45 case 的 processed 数据
8. 增加 preprocessing 层的 validation / benchmark

## 2.2 非范围

M1.5 不做：

1. repeat detection
2. hem detection
3. Pattern IR 真正重建
4. stitch semantic
5. DST 真实编译
6. 复杂 GUI
7. 方案 B 检索增强

---

# 3. M1.5 的设计原则

## 3.1 先稳定输入，再谈算法

M2 的算法不应建立在假 preprocessing 上。

## 3.2 raw 与 processed 职责分离

raw 是输入资产，processed 是系统产物。

## 3.3 优先复用已有 `*_rmbg.png`

你已经有人手或历史流程生成的 `*_rmbg.png`，这部分资产不能浪费。

## 3.4 输出必须无损

mask / fg 均使用 PNG，不再使用 JPG。

## 3.5 一次设计兼容两类来源

* 原图已有 `*_rmbg.png`
* 仅有原图，需要在线或离线调用 RMBG

## 3.6 保留兼容层，逐步迁移

当前 Evidence Pack 里可能已有 `alpha_path` 字段。M1.5 不要一次性把后续全部打断，应采用兼容过渡。

---

# 4. M1.5 完成后的正确数据流

```text
datasets/raw/CASE_xxxx
   ├ full_1.jpg
   ├ detail_1.jpg
   ├ hem_1.jpg
   ├ full_1_rmbg.png      (可选)
   ├ detail_1_rmbg.png    (可选)
   ├ hem_1_rmbg.png       (可选)
   └ source.dst           (可选)

        ↓ intake
        ↓ preprocessing (real)
datasets/processed/CASE_xxxx/preprocessing
   ├ full_1.mask.png
   ├ full_1.fg.png
   ├ full_1.rgba.png          (可选，debug)
   ├ detail_1.mask.png
   ├ detail_1.fg.png
   ├ hem_1.mask.png
   ├ hem_1.fg.png
   └ preprocessing_summary.json

        ↓ geometry
        ↓ evidence_pack.json
        ↓ M2 repeat / hem
```

---

# 5. preprocessing 的输入设计

## 5.1 输入文件类型

每个原始图像 view 当前可能有两种来源：

### 来源 A：已有原图 + 已有 `*_rmbg.png`

例如：

```text
full_1.jpg
full_1_rmbg.png
```

### 来源 B：只有原图

例如：

```text
full_1.jpg
```

---

## 5.2 命名规则（沿用当前 README）

根据你当前 raw 目录约定：

* `full_*.jpg|jpeg|png`
* `detail_*.jpg|jpeg|png`
* `hem_*.jpg|jpeg|png`
* 对应可选：

  * `<stem>_rmbg.png`

这套约定已经足够，不需要新增 metadata。

---

## 5.3 输入来源优先级

对每个 view，preprocessing 按以下优先级处理：

### 规则 1

如果存在 `<stem>_rmbg.png`，则优先消费该文件。

### 规则 2

如果不存在 `<stem>_rmbg.png`，则调用真实 RMBG 推理。

### 规则 3

如果两者都不可用，则该 view 标记 preprocessing failure。

---

# 6. preprocessing 的输出设计

## 6.1 输出文件命名（正式版）

对于每个原始图像 `<stem>.<ext>`，输出：

```text
<stem>.mask.png
<stem>.fg.png
```

可选 debug：

```text
<stem>.rgba.png
<stem>.preview.png
```

---

## 6.2 不再使用的旧格式

以下旧格式应废弃：

```text
<stem>.alpha.jpg
<stem>.fg.jpg
```

原因：

### `.alpha.jpg` 不合理

* JPEG 有损
* 不适合二值/概率 mask
* 不支持透明语义
* 容易造成边缘污染
* 在某些图像模式下会触发保存异常

### `.fg.jpg` 也不理想

虽然前景图可以存 JPG，但当前为了流程一致性、避免压缩伪影，建议统一使用 PNG。

---

## 6.3 每个输出文件的语义

### `<stem>.mask.png`

单通道 mask，推荐：

* 0 = 背景
* 255 = 前景

如果将来需要概率图，可另加：

```text
<stem>.mask_prob.png
```

但 M1.5 不需要。

### `<stem>.fg.png`

前景图，即：

```text
fg = source_rgb × mask
```

背景像素置零或透明转黑均可，但必须一致。

### `<stem>.rgba.png`（可选）

用于 debug，保存完整的前景 RGBA，便于人工检查。

---

# 7. preprocessing 的核心处理逻辑

## 7.1 总流程

对于每个 view：

```text
读取原图
   ↓
判断是否存在 *_rmbg.png
   ↓
A: 有 → 读取已有 rmbg
B: 无 → 调用 BRIA-RMBG
   ↓
规范化为 RGBA / mask / fg
   ↓
保存 .mask.png / .fg.png
   ↓
记录 summary
```

---

## 7.2 A 路径：消费已有 `*_rmbg.png`

### 输入

* `source image`
* `source_rmbg.png`

### 处理逻辑

1. 读取 `*_rmbg.png`
2. 确保其模式可处理：

   * 若 RGBA：直接拆 A 通道为 mask，RGB 为 fg
   * 若 RGB：需要根据非黑背景或透明度推断，不推荐，记录 warning
3. 生成：

   * `mask.png`
   * `fg.png`

### 优点

* 无需再次调用 RMBG
* 节省推理时间
* 直接复用已有资产

---

## 7.3 B 路径：在线调用 RMBG

### 输入

* 原图

### 处理逻辑

1. 调用 BRIA-RMBG 或你指定的 RMBG 模型
2. 获得 RGBA 或 mask+fg
3. 统一转换成：

   * `mask.png`
   * `fg.png`

### 要求

* 接口要可替换
* 失败可重试
* 失败要落到 preprocessing_summary，而不是直接静默
* 当前工程实现建议通过配置切换 backend，例如：

`	ext
PREPROCESSING_RMBG_BACKEND=existing_only | local_bria
PREPROCESSING_RMBG_DEVICE=cuda | cpu
PREPROCESSING_RMBG_MODEL_ID=briaai/RMBG-2.0
PREPROCESSING_RMBG_INPUT_SIZE=1024
`

---

## 7.4 图像模式规范化

这是 M1.5 最容易出 bug 的点。

必须统一处理以下模式：

* RGB
* RGBA
* L
* P
* CMYK（若遇到）
* 带 EXIF orientation 的 JPEG

### 规范化要求

#### 原图

在任何进一步处理前，统一做：

1. EXIF orientation 修正
2. 转换到 RGB

#### `*_rmbg.png`

统一读取后：

* 若为 RGBA：

  * `mask = A`
  * `fg = RGB`
* 若不是 RGBA：

  * 记录 warning
  * 尝试保守处理
  * 如无法可靠恢复，则标记失败

---

# 8. 关键实现细节

## 8.1 EXIF orientation 修正

必须在读取原图后立即处理。
否则同一张手机图片在 pipeline 和人工查看中的方向可能不一致。

实现建议：

* PIL 读取后先做 exif transpose

---

## 8.2 mask 的生成规则

若来自 RGBA：

```text
mask = alpha_channel
```

并可做最小后处理：

* clip 到 [0,255]
* 可选小噪点清理（M1.5 可以先不做）

---

## 8.3 fg 的生成规则

如果来自 RGBA：

```text
fg_rgb = rgba[:,:,:3]
mask   = rgba[:,:,3]
fg = fg_rgb * (mask / 255)
```

输出 `fg.png`

---

## 8.4 文件格式要求

### mask.png

* 单通道
* 8-bit PNG

### fg.png

* RGB PNG

### 不允许

* 把 RGBA 直接写成 JPG
* 把 mask 写成 JPG

---

# 9. preprocessing_summary 设计

每个 case 输出：

```text
datasets/processed/CASE_xxxx/preprocessing/preprocessing_summary.json
```

建议结构：

```json
{
  "case_id": "CASE_000036",
  "version": 1,
  "views": [
    {
      "view_id": "view_core_05",
      "filename": "detail_5.jpg",
      "source_mode": "existing_rmbg",
      "rmbg_source_path": "datasets/raw/CASE_000036/detail_5_rmbg.png",
      "mask_path": "datasets/processed/CASE_000036/preprocessing/detail_5.mask.png",
      "fg_path": "datasets/processed/CASE_000036/preprocessing/detail_5.fg.png",
      "image_mode_in": "RGBA",
      "image_mode_out": "RGB",
      "mask_coverage": 0.42,
      "issues": []
    }
  ],
  "summary": {
    "total_views": 7,
    "success_views": 7,
    "failed_views": 0
  }
}
```

---

# 10. Evidence Pack 的修改方案

## 10.1 现状

当前 Evidence Pack 很可能仍写：

* `alpha_path`
* `fg_path`

## 10.2 M1.5 建议

采用 **兼容过渡**：

### 正式字段

* `mask_path`
* `fg_path`

### 兼容字段（过渡期可保留）

* `alpha_path` = 同 `mask_path`

也就是：

```json
{
  "mask_path": "....detail_5.mask.png",
  "alpha_path": "....detail_5.mask.png",
  "fg_path": "....detail_5.fg.png"
}
```

这样：

* 现有代码不至于全崩
* M2 新代码可以直接读 `mask_path`
* 后续再逐步移除 `alpha_path`

---

# 11. 需要修改的模块

## 11.1 `services/preprocessing_service/service.py`

这是 M1.5 的核心主模块。

需要从“stub 复制/占位”改成“真实分流处理”。

应拆出：

* `load_source_image()`
* `load_existing_rmbg()`
* `run_live_rmbg()`
* `build_mask_from_rgba()`
* `build_fg_from_rgba()`
* `save_mask_png()`
* `save_fg_png()`

---

## 11.2 `services/intake_service/service.py`

目前已经能自动扫描 views。
M1.5 只需增加：

* 检测对应 `*_rmbg.png` 是否存在
* 将其作为 view 的 side info 或 summary 信息提供给 preprocessing

但这一步也可以留给 preprocessing 自己扫描。

---

## 11.3 `pipelines/build_evidence_pack/pipeline.py`

需要改：

* 从 preprocessing 结果中读取 `mask_path` / `fg_path`
* 写入 Evidence Pack
* 兼容 `alpha_path`

---

## 11.4 `schemas/evidence_pack.schema.json`

需要更新 view 字段：

### 新增正式字段

* `mask_path`

### 兼容保留

* `alpha_path`

建议先保留两者均非 required，待 M2 稳定后再正式切换。

---

# 12. 建议新增的代码组织

```text
services/
  preprocessing_service/
    service.py
    io.py
    converters.py
    backends.py
    summary.py

libs/
  image/
    load.py
    save.py
    exif.py
    mask_ops.py
    fg_ops.py
```

---

# 13. 详细开发步骤

## Step 1：冻结 M1.5 的输出契约

先确定：

* 正式输出为 `mask.png` / `fg.png`
* preprocessing_summary.json 结构
* Evidence Pack 字段更新方案

交付物：

* 文档更新
* schema 更新

---

## Step 2：实现图像读取与模式规范化

目标：

* 任何输入图像先归一化
* EXIF 修正
* RGB / RGBA 正规化

交付物：

* `load_source_image()`
* `normalize_mode()`

---

## Step 3：实现已有 `*_rmbg.png` 的消费逻辑

目标：

* 若存在 `*_rmbg.png`，优先消费
* 拆出 mask 和 fg

交付物：

* `load_existing_rmbg()`
* `build_mask_from_rgba()`
* `build_fg_from_rgba()`

---

## Step 4：实现 live RMBG backend

目标：

* 当缺少 `*_rmbg.png` 时，可真实调用 RMBG

交付物：

* `run_live_rmbg()`
* backend config
* 错误处理

---

## Step 5：实现统一保存逻辑

目标：

* 保存 `mask.png`
* 保存 `fg.png`
* 可选保存 `rgba.png`
* 杜绝 `.alpha.jpg`

交付物：

* `save_mask_png()`
* `save_fg_png()`

---

## Step 6：实现 preprocessing_summary.json

目标：

* 每个 view 的处理路径、来源、覆盖率、错误都可追踪

交付物：

* `summary.py`
* `preprocessing_summary.json`

---

## Step 7：更新 Evidence Pack

目标：

* 引用真实 preprocessing 结果

交付物：

* 更新 `build_evidence_pack`
* 更新 schema
* 更新 example json

---

## Step 8：批量重建 45 case 的 processed

目标：

* 清理旧的 stub 结果
* 重建新的 preprocessing 输出

建议执行：

1. 备份旧 processed
2. 删除旧 `processed/<case_id>/preprocessing/`
3. 批跑 benchmark

---

## Step 9：建立 M1.5 验收 benchmark

建议新增：

```text
datasets/benchmark/
  m1_5_smoke.json
  m1_5_full.json
  m1_5_special.json
```

### smoke

5 个最典型 case

### full

全部 45 case

### special

历史异常 case：

* CASE_000008
* CASE_000036
* 以后继续补

---

# 14. M1.5 验收标准

## 14.1 功能验收

### 每个成功 view 必须生成

* `mask.png`
* `fg.png`

### 不再生成

* `.alpha.jpg`
* `.fg.jpg`

### 若 raw 中存在 `*_rmbg.png`

必须优先消费它，而不是重复调用 RMBG

### 若不存在 `*_rmbg.png`

必须能走 live RMBG 或明确失败

---

## 14.2 数据质量验收

对 smoke 集人工抽查：

* `mask.png` 是否确实只覆盖前景
* `fg.png` 是否已去背景
* 不存在几百字节空文件
* 文件可正常打开
* 模式正确

---

## 14.3 工程验收

* `run-m0-m1-benchmark` 或新的 `run-m1-5-benchmark` 可批跑
* full benchmark 成功率可接受
* 失败 case 有明确 summary 与 review 信息
* processed 目录结构一致

---

# 15. 迁移策略

## 15.1 对旧 processed 的态度

当前已有很多 stub 产物。
这些应视为：

> **无效缓存，不是可信资产。**

处理原则：

* 不继续复用旧 `.alpha.jpg`
* 不继续复用旧 `.fg.jpg`
* 统一由 M1.5 重新生成

---

## 15.2 对旧代码的态度

旧 stub 逻辑不要硬删，但应降级为：

* fallback
* debug
* 已废弃兼容层

---

# 16. 风险与控制

## 风险 1：`*_rmbg.png` 质量参差不齐

控制：

* 允许消费，但必须记录 `source_mode=existing_rmbg`
* 后续若发现质量差，可单独回刷

## 风险 2：不同图片模式导致崩溃

控制：

* 统一做模式规范化
* 统一输出 PNG

## 风险 3：批量重建耗时

控制：

* 先 smoke，再 full
* 优先消费现有 `*_rmbg.png`

## 风险 4：Evidence Pack 兼容性被打断

控制：

* 过渡期同时保留 `mask_path` / `alpha_path`

---

# 17. M1.5 完成后的系统状态

完成后，系统才真正具备：

```text
可信 raw
  ↓
可信 preprocessing
  ↓
可信 Evidence Pack
  ↓
可启动 M2 repeat / hem
```

这一步完成后，M2 才不是“拿假输入做真算法”。

---

# 18. M1.5 完成后的下一步

M1.5 完成后，按这个顺序进入 M2：

## M2A

Evidence Reliability Layer

## M2B

Repeat Hypothesis Engine

## M2C

Hem Band Hypothesis Engine

## M2D

Joint Selection + Pattern IR v1

---

# 19. 一句话结论

> **M1 解决的是“证据链结构存在”，M1.5 解决的是“证据链内容可信”。**

没有 M1.5，M2 只是形式上开始；
有了 M1.5，M2 才真正有可靠输入基础。

---
