# 数据组织与 case 约定

本文档定义当前主链使用的 dataset 结构。`raw` 只存输入资产，`processed` 只存系统生成物，两者不能混写。

## 1. 目录结构

```text
datasets/
  raw/
    CASE_000123/
      case_meta.json
      full_1.jpg
      detail_1.jpg
      hem_1.jpg
      full_1_rmbg.png
      source.dst
  processed/
    CASE_000123/
      preprocessing/
        full_1.mask.png
        full_1.fg.png
        preprocessing_summary.json
      geometry/
        summary.json
      evidence_pack.json
      review_state.json
      previews/
  annotations/
    CASE_000123/
      gt_repeat.json
      gt_regions.json
      gt_panel.json
  benchmark/
    m0_m1_minimal_cases.json
```

## 2. raw 约定

### 2.1 case identity

`CASE_000123` 这一级目录名就是 case identity。`case_meta.json` 不应重复存 `case_id`。

### 2.2 原始图片命名

允许的原始图片命名：

* `full_*.jpg|jpeg|png`
* `detail_*.jpg|jpeg|png`
* `hem_*.jpg|jpeg|png`

### 2.3 可选 RMBG 输入

如果某张原图已有去背景结果，则放在同一 case 目录下：

* `<stem>_rmbg.png`

例如：

* `full_1.jpg` 对应 `full_1_rmbg.png`
* `detail_3.jpg` 对应 `detail_3_rmbg.png`

### 2.4 其他允许资产

* `source.dst` 可作为参考 DST 输入

### 2.5 不允许回写 processed 产物

不要把以下文件写回 `datasets/raw/CASE_xxx/`：

* `*.mask.png`
* `*.fg.png`
* `preprocessing_summary.json`
* `evidence_pack.json`
* 任何 geometry / IR / benchmark 结果

## 3. `case_meta.json` 最小字段

建议的最小字段：

* `panel_height`
* `needle_pitch_cm`
* `has_hem`

如果未显式提供 `views`，intake 层会根据命名规则自动扫描。

## 4. processed 约定

### 4.1 preprocessing 正式输出

M1.5 起 preprocessing 正式输出只允许：

* `*.mask.png`
* `*.fg.png`
* `preprocessing_summary.json`

可选 debug 输出不作为正式契约。

### 4.2 废弃输出

以下格式视为旧 stub 产物，不得再新增：

* `*.alpha.jpg`
* `*.fg.jpg`

## 5. 契约联动

如果修改了 preprocessing 输出命名、Evidence Pack 中的路径字段，必须同步更新：

* `schemas/evidence_pack.schema.json`
* `schemas/examples/evidence_pack.example.json`
* `docs/engineering/m1_5_real_preprocessing_upgrade.md`
* `datasets/raw/README.md`
