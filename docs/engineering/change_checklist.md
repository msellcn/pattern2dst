# Change Checklist

本文定义 `pattern2dst` 中常见改动类型的联动更新要求。  
目的：避免“代码改了，但 schema / example / 文档 / benchmark 没跟上”。

---

## 1. 修改 preprocessing 相关逻辑

### 典型改动
- 改 `services/preprocessing_service/`
- 改 mask / fg 的生成方式
- 改输入来源（已有 `*_rmbg.png` / 在线 RMBG）
- 改 preprocessing summary 结构
- 改输出文件名

### 必须同步检查
- `pipelines/build_evidence_pack/pipeline.py`
- `schemas/evidence_pack.schema.json`
- `schemas/examples/evidence_pack.example.json`
- `docs/engineering/m1_5_real_preprocessing_upgrade.md`

### 必须确认
- 是否仍输出 `*.mask.png`
- 是否仍输出 `*.fg.png`
- 是否杜绝 `*.alpha.jpg`
- Evidence Pack 中 view 字段是否仍合法
- benchmark 至少跑 smoke

---

## 2. 修改 intake / dataset 扫描规则

### 典型改动
- 调整 `full_* / detail_* / hem_*` 扫描方式
- 改 `case_meta.json` 字段
- 改 case identity 规则
- 增加或减少允许文件类型

### 必须同步检查
- `datasets/raw/README.md`
- `docs/engineering/dataset_convention.md`
- `services/intake_service/service.py`
- 若影响 benchmark 解析，更新 benchmark 相关文档/脚本

### 必须确认
- 目录名是否仍然是 case identity
- 命名规则是否仍清晰且唯一
- 是否引入双重数据源（文件名 vs metadata）冲突

---

## 3. 修改 Evidence Pack 结构

### 典型改动
- 增加 / 删除 view 字段
- 更改 `input_params`
- 更改 preprocessing summary 的引用方式

### 必须同步检查
- `schemas/evidence_pack.schema.json`
- `schemas/examples/evidence_pack.example.json`
- `docs/architecture/ir_design.md`
- 所有读取 Evidence Pack 的 service / pipeline

### 必须确认
- schema 与 example 一致
- 老字段是否需要兼容层
- benchmark / validate-schema 是否能通过

---

## 4. 修改 Pattern IR / Semantic IR / Stitch Plan IR

### 典型改动
- 增加顶层字段
- 修改版本号策略
- 更改 required 字段
- 增加新的 hypothesis 结构

### 必须同步检查
- 对应 `schemas/*.schema.json`
- 对应 `schemas/examples/*.json`
- `docs/architecture/ir_design.md`
- 使用该 IR 的 pipeline / service

### 必须确认
- `version` 类型是否仍为 integer
- 新字段是否真的属于当前阶段
- 是否需要兼容旧字段

---

## 5. 修改 repeat / hem 算法

### 典型改动
- 新增 scorer
- 改打分权重
- 改候选生成策略
- 改 joint selection 规则

### 必须同步检查
- `docs/algorithms/repeat_hypothesis_engine.md`
- `docs/algorithms/hem_band_hypothesis.md`
- `docs/algorithms/joint_selection_pattern_ir.md`（若存在）
- 相关 evaluation / benchmark 配置

### 必须确认
- 输出结构是否仍与 Pattern IR 对齐
- score breakdown 是否仍可解释
- 是否需要增加 special benchmark

---

## 6. 修改 benchmark 结构

### 典型改动
- 新增 `smoke/full/special`
- 新增 m1_5 / m2 benchmark
- 调整 benchmark json 字段

### 必须同步检查
- `docs/engineering/roadmap_v1.md`（如影响阶段验收）
- benchmark README / 说明文档
- benchmark runner

### 必须确认
- smoke 是否足够小而稳定
- full 是否覆盖完整数据集
- special 是否覆盖历史异常 case

---

## 7. 修改导出 / 编译逻辑

### 典型改动
- 改 DST stub/export
- 改 machine profile
- 改 stitch plan 结构

### 必须同步检查
- `schemas/stitch_plan_ir.schema.json`
- `schemas/examples/stitch_plan_ir.example.json`
- `schemas/machine_profile.schema.json`
- `docs/compiler/*`（如果已存在）
- export service / compiler service

### 必须确认
- 是否仍能跑通 `run-stub-pipeline`
- 旧示例是否失效

---

## 8. 修改目录结构或新增模块

### 典型改动
- 新增 service / libs 模块
- 调整 docs 层级
- 增加新的 outputs 目录

### 必须同步检查
- `docs/engineering/repo_convention.md`
- 必要时更新 `AGENTS.md`
- 若影响 dataset，更新 `datasets/raw/README.md`

### 必须确认
- 新目录是否真的有必要
- 是否与现有职责重复
- 是否会让项目边界再次模糊

---

## 9. 提交前统一检查

每次提交至少回答以下问题：

1. 我改动的是哪个层级：dataset / preprocessing / evidence / repeat / hem / ir / compiler？
2. 这一层级是否有 schema？
3. 这一层级是否有 example？
4. 这一层级是否有文档？
5. 这一层级是否需要 benchmark 回归？
6. 我是否引入了临时命名或样本特化逻辑？

任一项回答不清楚，说明改动还没收口。
````

---
