# Task Routing

本文定义 Codex / 开发者在处理不同任务前，应该优先阅读哪些文档。  
目的：避免“凭感觉改代码”，改完才发现违背项目约定。

---

## 1. 修改 preprocessing / fg / mask / rmbg

### 先看
- `AGENTS.md`
- `docs/engineering/m1_5_real_preprocessing_upgrade.md`
- `docs/engineering/change_checklist.md`
- `docs/engineering/dataset_convention.md`
- `datasets/raw/README.md`

### 再动
- `services/preprocessing_service/`
- `pipelines/build_evidence_pack/`
- `schemas/evidence_pack.schema.json`

---

## 2. 修改 dataset 命名 / case 结构 / case_meta

### 先看
- `AGENTS.md`
- `docs/engineering/dataset_convention.md`
- `datasets/raw/README.md`
- `docs/engineering/change_checklist.md`

### 再动
- `services/intake_service/`
- benchmark json
- 相关 README / schema

---

## 3. 修改 Evidence Pack

### 先看
- `AGENTS.md`
- `docs/architecture/ir_design.md`
- `docs/engineering/change_checklist.md`
- `docs/engineering/m1_5_real_preprocessing_upgrade.md`（若与 preprocessing 有关）

### 再动
- `schemas/evidence_pack.schema.json`
- `schemas/examples/evidence_pack.example.json`
- `pipelines/build_evidence_pack/`

---

## 4. 修改 repeat 相关逻辑

### 先看
- `AGENTS.md`
- `docs/algorithms/repeat_hypothesis_engine.md`
- `docs/architecture/ir_design.md`
- `docs/engineering/change_checklist.md`

### 再动
- `services/repeat_service/`
- `libs/repeat/`
- repeat evaluation / benchmark

---

## 5. 修改 hem 相关逻辑

### 先看
- `AGENTS.md`
- `docs/algorithms/hem_band_hypothesis.md`
- `docs/architecture/ir_design.md`
- `docs/engineering/change_checklist.md`

### 再动
- `services/hem_service/`
- `libs/hem/`
- hem evaluation / benchmark

---

## 6. 修改 Pattern IR / Semantic IR / Stitch Plan IR

### 先看
- `AGENTS.md`
- `docs/architecture/ir_design.md`
- `docs/engineering/change_checklist.md`

### 再动
- `schemas/*.schema.json`
- `schemas/examples/*.json`
- 对应 pipeline / service

---

## 7. 修改 benchmark / regression 流程

### 先看
- `AGENTS.md`
- `docs/engineering/roadmap_v1.md`
- `docs/engineering/change_checklist.md`

### 再动
- `datasets/benchmark/*.json`
- benchmark runner
- README / 说明文档

---

## 8. 修改目录结构 / 新增模块

### 先看
- `AGENTS.md`
- `docs/engineering/repo_convention.md`
- `docs/engineering/change_checklist.md`

### 再动
- 顶层目录
- docs
- services / libs / pipelines

---

## 9. 不确定该看什么时

默认顺序：

1. `AGENTS.md`
2. `docs/engineering/task_routing.md`
3. `docs/engineering/change_checklist.md`
4. 对应任务的专用文档

如果仍不清楚，不要直接写代码，先明确“这次改动属于哪一层”。
```

---