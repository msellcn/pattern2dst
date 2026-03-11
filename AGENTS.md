# AGENTS.md

## 1. 项目定位

`pattern2dst` 是一个围绕以下主链构建的平台项目：


实拍多图 + 参数
  -> preprocessing / evidence pack
  -> repeat / hem hypotheses
  -> Pattern IR
  -> Semantic IR
  -> Stitch Plan IR
  -> DST export


当前重点阶段：

* M1.5：Real Preprocessing Upgrade
* M2：Repeat / Hem / Pattern IR v1

---

## 2. 最高优先级规则

1. **不要绕过既有架构层级。**

   * `services/`：服务边界逻辑
   * `libs/`：可复用、无状态底层能力
   * `pipelines/`：流程编排
   * `schemas/`：正式契约
   * `docs/`：生效中的设计与规范

2. **不要把实验脚本直接并入主链。**

   * 探索性代码放 `experiments/`
   * 进入主链前必须先稳定接口、补测试、补文档

3. **不要在未经约定的情况下发明新目录或新命名。**

   * 先遵循 `docs/engineering/repo_convention.md`
   * 需要新增结构时，先更新文档再落代码

4. **所有 IR / Evidence Pack / Dataset 契约变更，必须同步更新 schema 与 example。**

   * 改 `schemas/*.schema.json`
   * 同步改 `schemas/examples/*.json`
   * 必要时同步改 `docs/architecture/ir_design.md`

5. **Preprocessing 输出禁止使用旧格式。**

   * 禁止新增：`*.alpha.jpg`
   * 禁止新增：`*.fg.jpg`
   * 正式输出只允许：

     * `*.mask.png`
     * `*.fg.png`

6. **raw 与 processed 不得混淆。**

   * `datasets/raw/` 只放输入资产
   * `datasets/processed/` 只放系统生成物
   * 不要把中间产物写回 raw

7. **改公共逻辑后，必须至少跑 smoke benchmark。**

   * 单 case 调试：`run-stub-pipeline --case-id ...`
   * 批量回归：benchmark

---

## 3. 目录落点规则

### `services/`

适合放：

* intake / preprocessing / geometry / repeat / hem / review / compiler 等服务边界逻辑

不适合放：

* 与具体业务无关的通用函数
* notebook 式临时代码
* 仅服务某个样本的 patch

### `libs/`

适合放：

* 图像读写
* mask/fg 转换
* 周期评分函数
* 视图可靠性打分
* schema 校验
* path utilities

不适合放：

* 直接感知 case 状态的流程逻辑
* 依赖 CLI / pipeline 顺序的逻辑

### `pipelines/`

适合放：

* `build_evidence_pack`
* `run_full_case`
* benchmark runner

不适合放：

* 具体算法实现细节
* 大量图像处理函数

### `docs/`

必须只保留仍然生效的文档，不要把临时讨论随手丢进去。

---

## 4. 当前 dataset 约定

### raw

目录命名即 case identity：

```text
datasets/raw/CASE_000001/
```

`case_meta.json` 只存参数，不重复存目录 identity。

原图命名约定：

* `full_*.jpg|jpeg|png`
* `detail_*.jpg|jpeg|png`
* `hem_*.jpg|jpeg|png`

可选已有 preprocessing 输入：

* `<stem>_rmbg.png`

### processed

由系统生成，不可人工随意编辑。

---

## 5. 修改前必须先看什么

根据任务类型先读对应文档：

* 改 preprocessing：`docs/engineering/m1_5_real_preprocessing_upgrade.md`
* 改目录/落点：`docs/engineering/repo_convention.md`
* 改 dataset 规则：`docs/engineering/dataset_convention.md`
* 改 repeat：`docs/algorithms/repeat_hypothesis_engine.md`
* 改 hem：`docs/algorithms/hem_band_hypothesis.md`
* 改 Pattern IR：`docs/architecture/ir_design.md`
* 改 milestone / 执行计划：`docs/engineering/roadmap_v1.md` 和相关 execution plan

---

## 6. 文档联动规则

以下变更必须同步更新文档：

### 改 dataset 命名 / case 约定

同步更新：

* `datasets/raw/README.md`
* `docs/engineering/dataset_convention.md`

### 改 preprocessing 输入输出

同步更新：

* `docs/engineering/m1_5_real_preprocessing_upgrade.md`
* `schemas/evidence_pack.schema.json`
* `schemas/examples/evidence_pack.example.json`

### 改 IR 顶层结构

同步更新：

* `docs/architecture/ir_design.md`
* 对应 `schemas/*.schema.json`
* 对应 `schemas/examples/*.json`

### 改 benchmark 结构或新增 split

同步更新：

* `docs/engineering/change_checklist.md`
* `datasets/benchmark/README.md`（如果存在）
* 相关 benchmark json

---

## 7. Benchmark 规则

推荐分三类：

* `smoke`：快速回归，小集合
* `full`：全量回归
* `special`：历史异常 case 集

原则：

* 改公共逻辑先跑 smoke
* 修特殊 bug 跑 special
* 阶段性合并前跑 full

---

## 8. 禁止事项

1. 不要直接在主链里 hardcode 某个具体 case 的特殊逻辑
2. 不要新增未文档化的输出文件名格式
3. 不要修改 schema 却不改 example
4. 不要修改 dataset 约定却不改 README
5. 不要把“占位/stub 产物”当成正式算法输入而不显式说明
6. 不要把 `raw` 目录中的 `*_rmbg.png` 当成 processed 产物回写逻辑的一部分
7. 不要在没有 benchmark 回归的情况下声称“已经稳定”

---

## 9. 提交前自检

在提交任何代码前，逐项确认：

* 我修改的代码放在正确目录了吗？
* 是否改动了 schema？如果改了，example 是否同步？
* 是否改动了 dataset 约定？如果改了，README 是否同步？
* 是否改动了 preprocessing 输出格式？是否仍使用 `mask.png` / `fg.png`？
* 是否需要补测试？
* 是否至少跑了相关 smoke 或 special benchmark？
* 是否需要补文档？

如果以上任一项答案不确定，先不要提交。

````

---