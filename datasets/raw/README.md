# datasets/raw

本目录存放当前阶段的实验数据集。

当前采用 **按 case 平铺 + 强命名约定** 的最小方案，优先目标是：

- 低维护成本
- 低理解成本
- 方便脚本直接扫描
- 避免前期过度设计

## 1. CASE 定义

一个 `CASE_XXXXXX` 表示一个独立的逻辑样本。

同一个 CASE 下的文件应共同描述同一个分析对象，例如：

- 同一块布 / 同一花型 / 同一门幅
- 同一组全景图、下摆图、细节图、参考 DST

---

## 2. 目录结构

```text
datasets/raw/
  README.md
  CASE_000001/
    full_01.jpg
    hem_01.jpg
    detail_01.jpg
    detail_02.jpg
    full_01_rmbg.png
    hem_01_rmbg.png
    detail_01_rmbg.png
    detail_02_rmbg.png
    source.dst
  CASE_000002/
    ...
```

## 3. 允许放入 CASE 目录的文件

当前阶段，`CASE_XXXXXX/` 根目录只允许放这三类文件：

1. 原始图片
2. RMBG 处理后的图片
3. 参考 DST 文件

不要把 processed 产物回写到 raw，例如：

* `*.mask.png`
* `*.fg.png`
* `preprocessing_summary.json`
* `evidence_pack.json`

---

## 4. 命名规则

### 4.1 原始图片

全景图：
full_01.jpg
full_02.jpg

下摆图：
hem_01.jpg
hem_02.jpg

细节图：
detail_01.jpg
detail_02.jpg

要求：
* 使用小写英文
* 使用下划线
* 编号建议统一
* 扩展名可为 `.jpg` / `.jpeg` / `.png`

当前仓库中同时存在 `full_01.jpg` 和 `full_1.jpg` 这两类历史编号。主链脚本必须兼容读取，但新样本应尽量保持单个 case 内编号风格一致。

---

### 4.2 RMBG 图片

RMBG 图必须与原图一一对应，命名规则为：
<原图主名>_rmbg.png

例如：
full_01.jpg   -> full_01_rmbg.png
hem_01.jpg    -> hem_01_rmbg.png
detail_02.jpg -> detail_02_rmbg.png

要求：
* 统一使用 `_rmbg` 后缀
* 推荐统一使用 `.png`
* 若含透明通道，必须使用 `.png`

---

### 4.3 参考 DST

当前阶段默认每个 case 只有一个主参考 DST：
source.dst

不要使用：

* `最终版.dst`
* `可用版.dst`
* `01_source.dst`

除非未来明确支持一个 case 多个参考 DST，否则统一用 `source.dst`。

---

## 5. 对应关系

RMBG 图与原图通过文件主名对应。
例如：
full_01.jpg
full_01_rmbg.png
表示 `full_01_rmbg.png` 是 `full_01.jpg` 的去背景结果。

脚本侧应保证：
* 每个 RMBG 图都能找到唯一原图
* 原图与 RMBG 图命名一致，只差 `_rmbg`
* 若找不到对应关系，则视为数据不规范

---

## 6. 禁止放入 CASE 根目录的文件

以下文件不要直接放入 `CASE_XXXXXX/` 根目录：

### 调试 / 中间产物

* `*.mask.png`
* `*.fg.png`
* `*_mask.png`
* `*_vis.png`
* `*_debug.png`
* `*_overlay.png`
* `*_crop.png`
* `*_aligned.png`
* `*_preview.png`
* `*_skeleton.png`

### 算法输出

* `result.json`
* `report.json`
* `metrics.json`
* `output.dst`
* `pred.png`

### 临时乱命名文件

* `最终版.jpg`
* `这个可以用.png`
* `处理后.png`
* `test1.png`
* `tmp.png`

如果后续确实需要保存这些内容，再单独设计 `work/` 或 `outputs/` 目录，不要提前混入当前 case 根目录。

---

## 7. 命名总要求

所有文件名必须满足：
* 小写英文
* 下划线分隔
* 不使用空格
* 不使用中文文件名
* 不使用“最终版 / 新版 / test / tmp”这类临时语义

命名规则不是备注，是接口约定。

---

## 8. 合法示例

```text
CASE_000003/
  full_01.jpg
  hem_01.jpg
  detail_01.jpg
  detail_02.jpg
  full_01_rmbg.png
  hem_01_rmbg.png
  detail_01_rmbg.png
  detail_02_rmbg.png
  source.dst
```

---

## 9. 当前阶段原则

当前阶段优先：
* case 自包含
* 命名稳定
* 目录简单
* 方便人工维护和脚本扫描

当前阶段不追求目录语义的完全分层。
