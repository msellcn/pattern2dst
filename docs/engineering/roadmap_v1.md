# 开发计划

（在此编写开发计划。）

## 1. 文档目的

本文用于定义新项目的阶段性研发路线图，明确各里程碑的目标、范围、关键交付物、完成标准（DoD）、依赖关系与主要风险。

本文不承载细粒度执行任务。  
Milestone 0 / Milestone 1 的详细拆解见：

- `docs/engineering/execution_plan_m0_m1.md`

---

## 2. 总体阶段划分

本项目按以下五个里程碑推进：

- **Milestone 0：仓库定型与契约冻结**
- **Milestone 1：Evidence Pack 最小闭环打通**
- **Milestone 2：离散周期假设 + Pattern IR 初版**
- **Milestone 3：用户有限编辑 + 工程师接管闭环**
- **Milestone 4：Semantic IR + Stitch Plan IR + DST 初版导出**

当前阶段只展开 Milestone 0 / Milestone 1 的详细执行。  
Milestone 2~4 先保留目标与验收定义，不在当前阶段展开细粒度任务。

---

## 3. 里程碑总览

| 里程碑 | 名称 | 核心目标 | 当前状态 |
|---|---|---|---|
| M0 | 仓库定型与契约冻结 | 建立新仓库骨架、冻结 schema v1、确定 case 规范、跑通 stub 主链 | 当前重点 |
| M1 | Evidence Pack 最小闭环打通 | 打通 intake → preprocessing → geometry → evidence pack 的最小闭环 | 当前重点 |
| M2 | 离散周期假设 + Pattern IR 初版 | 输出 repeat top-k 候选与可编辑 Pattern IR 初版 | 待开始 |
| M3 | 用户有限编辑 + 工程师接管闭环 | 建立 review 状态机、用户修正、工程师接管闭环 | 待开始 |
| M4 | Semantic IR + Stitch Plan IR + DST 初版导出 | 打通 Pattern IR 到可导出 DST 的后半段主链 | 待开始 |

---

## 4. 当前执行重点

当前阶段只聚焦以下两项：

- **Milestone 0：仓库定型与契约冻结**
- **Milestone 1：Evidence Pack 最小闭环打通**

原因如下：

1. 新仓库必须先把目录、契约、数据规范与最小工程骨架稳定下来，避免再次滑向实验脚本堆积。
2. Evidence Pack 是 Repeat Service 与 Reconstruction Service 的共同输入面，必须先形成稳定底板。
3. 当前阶段的目标不是识别精度最大化，而是**主链闭环可运行、失败可见、契约可执行**。

详细执行清单见：

- `docs/engineering/execution_plan_m0_m1.md`

---

## 5. Milestone 0：仓库定型与契约冻结

### 5.1 目标

在开始真实算法开发前，冻结新仓库的目录、契约、case 规范与最小工程骨架，确保后续开发围绕统一主干推进。

### 5.2 范围

- 新仓库初始化
- 核心 schema v1 冻结
- case 数据规范确定
- benchmark 最小集组织方式确定
- 配置、日志、校验、测试骨架建立
- 全链 stub walking skeleton 打通

### 5.3 关键交付物

- 新仓库目录树
- `Pattern IR / Semantic IR / Stitch Plan IR / Review State / Evidence Pack` 的 schema v1
- 每个 IR 的最小合法 JSON 示例
- `case_meta.json` 规范
- benchmark loader
- CLI / pipeline skeleton
- 全链 stub 输出

### 5.4 完成标准（DoD）

- 任意工程师可创建一个合法 case
- schema 校验可通过
- benchmark case 能被加载与遍历
- pipeline skeleton 可运行到 stub 输出
- 至少 1 个 case 能从输入跑到导出 stub
- 中间文件落盘位置符合目录规范

### 5.5 主要依赖

- 新项目初始化蓝图
- IR 字段冻结
- case 规范冻结
- benchmark 最小样本集准备

### 5.6 主要风险

- schema 字段在编码中持续漂移
- 目录职责不清，导致新逻辑再次混堆
- benchmark 迟迟不落地，回归口径缺失
- 全链 stub 未先打通，后续各模块并行开发失控

---

## 6. Milestone 1：Evidence Pack 最小闭环打通

### 6.1 目标

打通从用户输入到 `evidence_pack.json` 落盘的最小可运行链路，并产出可人工检查的 debug preview。

### 6.2 范围

- intake service
- preprocessing service
- geometry service（最小版）
- evidence pack 写入
- preview 生成
- review_state 初版接入
- batch runner / benchmark 回归入口

### 6.3 关键交付物

- 输入校验与 case 建档
- BRIA-RMBG 接入
- alpha 后处理
- 基础几何 meta
- `evidence_pack.json`
- preview 调试产物
- 初版 `review_state.json`
- batch runner 与运行报告

### 6.4 完成标准（DoD）

- 3 个真实 case 可跑通 M1
- 能稳定生成 `evidence_pack.json`
- 输出满足 schema 校验
- 失败样本能进入明确状态而非 silent fail
- preview 可人工快速检查
- 输出可作为后续 Repeat / Reconstruction 输入

### 6.5 主要依赖

- M0 已完成
- BRIA-RMBG 接入可用
- benchmark 最小集已建立
- Evidence Pack schema 已冻结

### 6.6 主要风险

- preprocessing 结果质量波动过大
- geometry 字段设计不足，后续模块无法直接消费
- preview 缺失导致排错效率低
- review state 未接入，失败样本再次无状态漂移

---

## 7. Milestone 2：离散周期假设 + Pattern IR 初版

### 7.1 目标

在 `{P/3, P/2, P, 2P, 3P}` 离散先验约束下，输出可解释的 repeat 候选排序，并形成可编辑 Pattern IR 初版。

### 7.2 范围

- repeat_service
- reconstruction_service
- pattern_ir.v1 真实产出
- review_state 与 Pattern IR 联动

### 7.3 关键交付物

- repeat hypotheses top-k
- score breakdown
- fragment / instance / canonical panel 初版
- uncertainty map
- `pattern_ir.v1.json`

### 7.4 完成标准（DoD）

- benchmark 简单样本集可稳定输出 top-k 周期候选
- Pattern IR 结构闭合、可检查、可编辑
- 用户与工程师能基于 Pattern IR 继续操作

---

## 8. Milestone 3：用户有限编辑 + 工程师接管闭环

### 8.1 目标

让系统从“算法输出”升级为“生产闭环”，支持用户有限编辑与工程师接管修正。

### 8.2 范围

- editor_service
- 完整 review 状态机
- 用户侧最小编辑入口
- 工程师侧接管入口
- patch 历史记录

### 8.3 关键交付物

- 用户有限编辑能力
- 工程师修正能力
- patch 历史
- 状态流转闭环

### 8.4 完成标准（DoD）

- 失败 case 可进入用户修正或工程师接管流程
- 修正结果可回写 IR，不需要重做整条链
- 审核状态可追踪、可回放

---

## 9. Milestone 4：Semantic IR + Stitch Plan IR + DST 初版导出

### 9.1 目标

打通从 Pattern IR 到 Stitch Plan 再到 DST 导出的后半段主链。

### 9.2 范围

- semantic_service
- compiler_service
- export_service
- machine profile 初版
- DST 导出与预览

### 9.3 关键交付物

- `semantic_ir.v1.json`
- `stitch_plan_ir.v1.json`
- 至少 1 个 machine profile
- DST 导出
- 预览与验证结果

### 9.4 完成标准（DoD）

- 对通过审核的 case，可稳定导出 DST
- 编译规则参数化
- 输出可用于工艺评审与后续优化

---

## 10. 依赖关系

```text
M0 -> M1 -> M2 -> M3 -> M4