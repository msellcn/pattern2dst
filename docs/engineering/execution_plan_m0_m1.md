
---

# 2）`docs/engineering/execution_plan_m0_m1.md`

> 这份是**执行级清单**。  
> 直接给开发组照着做。

```md
# Execution Plan for Milestone 0 / Milestone 1

## 1. 文档目的

本文用于指导新项目 Milestone 0 与 Milestone 1 的具体执行，确保团队先完成“契约 + 骨架 + Evidence Pack”三件套，再进入 Repeat 与 Reconstruction 主攻阶段。

本文是执行级文档，不承担长期路线图职责。  
总路线图见：

- `docs/engineering/roadmap_v1.md`

---

## 2. 执行原则

1. 先契约，后实现
2. 先主链闭环，后模块优化
3. 先可跑通，后追求精度
4. 先让失败可见，后提升成功率
5. 不允许在 M0 / M1 阶段扩展到 M2 的复杂功能
6. 不允许在无 schema 的情况下边写边猜字段
7. 不允许把 notebook / 临时脚本直接升格为主链代码

---

## 3. 范围定义

### 3.1 本文覆盖范围

- Milestone 0：仓库定型与契约冻结
- Milestone 1：Evidence Pack 最小闭环打通

### 3.2 本文不覆盖范围

- Milestone 2：Repeat Service / Reconstruction Service 的细节实现
- Milestone 3：用户编辑与工程师接管完整交互
- Milestone 4：完整编译链与 DST 优化规则

---

## 4. Milestone 0 执行拆解

---

## M0-T1 新仓库初始化

### 目标

创建新仓库基础骨架，作为后续开发主干。

### 任务

- 创建仓库根目录结构
- 初始化 `pyproject.toml`
- 初始化 `.env.example`
- 初始化 `Makefile`
- 建立基础依赖管理
- 建立 `README.md`

### 产物

- 新仓库目录树
- 基础运行环境
- 项目启动说明

### 建议路径

- `README.md`
- `pyproject.toml`
- `.env.example`
- `Makefile`

### 完成标准

- 本地可安装依赖
- 项目可执行基础命令
- 目录结构与初始化蓝图一致

---

## M0-T2 文档与目录职责冻结

### 目标

明确新仓库内各目录的职责边界，防止仓库从第一周开始重新长歪。

### 任务

- 创建 `docs/product/`
- 创建 `docs/architecture/`
- 创建 `docs/engineering/`
- 创建 `docs/algorithms/`
- 创建 `schemas/`
- 创建 `configs/`
- 创建 `apps/`
- 创建 `services/`
- 创建 `libs/`
- 创建 `pipelines/`
- 创建 `datasets/`
- 创建 `evaluations/`
- 创建 `tests/`
- 创建 `experiments/`
- 创建 `legacy_refs/`
- 编写 `repo_convention.md`

### 产物

- 标准目录结构
- 目录职责约束文档

### 建议路径

- `docs/engineering/repo_convention.md`

### 完成标准

- 每个目录都有明确职责
- 团队成员对“文件该放哪里”有一致理解
- 目录职责已形成文档，而不是只存在口头共识

---

## M0-T3 核心 schema v1 冻结

### 目标

把现阶段讨论结果转成正式契约，停止字段层面的反复漂移。

### 任务

定义以下 schema：

- `evidence_pack.schema.json`
- `pattern_ir.schema.json`
- `review_state.schema.json`
- `semantic_ir.schema.json`
- `stitch_plan_ir.schema.json`
- `dataset_case.schema.json`

同时为每个 schema 提供：

- 最小合法 JSON 示例
- 版本字段
- 基础校验规则

### 产物

- 正式 schema 文件
- 示例 JSON 文件

### 建议路径

- `schemas/*.schema.json`
- `schemas/examples/*.json`

### 完成标准

- 所有 schema 可通过校验
- 示例 JSON 全部通过校验
- 字段命名与层级不再频繁变动

---

## M0-T4 case 规范与 benchmark 最小集冻结

### 目标

建立统一的数据组织方式和最小回归集。

### 任务

- 定义 `case_id` 规则
- 定义 `case_meta.json` 字段
- 定义 `raw / processed / annotations / benchmark` 目录规范
- 选取 benchmark 最小集：
  - 3 个简单 case
  - 2 个中等 case
  - 1 个困难 case
- 建立 benchmark 清单文件

### 产物

- 数据组织规范文档
- benchmark case 列表
- 样例 case

### 建议路径

- `docs/engineering/dataset_convention.md`
- `datasets/benchmark/*.json`

### 完成标准

- 任意工程师能按规范新建 case
- benchmark loader 能正确读取 case 列表
- case 数据不再依赖文件名猜语义

---

## M0-T5 工程底座建立

### 目标

建立最小可维护工程基础设施，为后续 service / pipeline 开发提供统一基座。

### 任务

- 日志初始化
- 配置加载器
- schema 校验工具
- CLI 入口
- pipeline runner 框架
- 单元测试框架
- regression 测试目录
- 基础异常定义

### 产物

- 工程基础设施
- 最小测试骨架
- 可执行 CLI

### 建议路径

- `apps/cli/`
- `libs/ir/`
- `libs/config/`
- `libs/logging/`
- `tests/unit/`
- `tests/regression/`

### 完成标准

- CLI 可启动
- 配置可读取
- schema 校验可调用
- 至少 1 个基础测试通过

---

## M0-T6 Walking Skeleton（全链 stub）打通

### 目标

在没有真实算法前，先验证主链的数据流、目录落盘与状态流转是成立的。

### 任务

实现最小 stub：

- intake stub
- evidence_pack stub
- pattern_ir stub
- review_state stub
- semantic_ir stub
- stitch_plan_ir stub
- export stub

### 产物

- 一条可运行的全链路 pipeline
- 中间文件落盘样例
- 全链日志

### 建议路径

- `pipelines/run_full_case/`
- `apps/cli/`
- `datasets/processed/<case_id>/`

### 完成标准

- 至少 1 个 case 能从头跑到尾
- 各阶段中间文件落盘位置正确
- 日志链路完整、可回放

---

## 5. Milestone 1 执行拆解

---

## M1-T1 Intake Service 最小版

### 目标

把用户输入转成合规 case，并建立原始数据归档与初始元数据。

### 任务

- 校验全景图是否存在
- 校验核心细节图是否存在
- 若 `has_hem=true`，校验下摆图是否存在
- 校验参数合法性：
  - `panel_height`
  - `needle_pitch_cm`
- 建立 `case_meta.json`
- 原始文件归档

### 产物

- intake service
- `case_meta.json`
- 原始数据标准入库

### 建议路径

- `services/intake_service/`
- `datasets/raw/<case_id>/case_meta.json`

### 完成标准

- 非法输入被显式拒绝
- 合法输入可完成建档
- 输入角色信息可追溯

---

## M1-T2 Preprocessing Service 最小版

### 目标

稳定产出 alpha、foreground 与基础质量评分。

### 任务

- 接入 BRIA-RMBG
- 统一预处理调用接口
- 生成 alpha
- 生成 foreground
- 做 alpha 后处理
- 输出基础质量指标

### 产物

- alpha 图
- foreground 图
- preprocessing summary

### 建议路径

- `services/preprocessing_service/`
- `datasets/processed/<case_id>/preprocessing/`

### 完成标准

- benchmark 中简单 case 可稳定生成 alpha
- 失败结果不会 silent fail
- 输出可进入 Evidence Pack

---

## M1-T3 Geometry Service 最小版

### 目标

输出最小可用的几何信息，为后续 Repeat / Reconstruction 提供统一接口。

### 任务

- 提取图像方向信息
- 提取基本边界信息
- 生成 geometry meta
- 定义视图归一化接口
- 预留 canonical transform 字段

### 产物

- geometry meta
- 归一化占位结果或最小结果

### 建议路径

- `services/geometry_service/`
- `datasets/processed/<case_id>/geometry/`

### 完成标准

- Evidence Pack 中几何字段完整
- 后续模块能直接读取 geometry meta
- geometry 结果可被 preview 审查

---

## M1-T4 Evidence Pack Writer

### 目标

把 intake / preprocessing / geometry 的结果统一写成标准化证据包。

### 任务

- 聚合 view 级信息
- 写入 `evidence_pack.json`
- 写入 version / issues / summary / geometry meta
- 规范路径与文件命名

### 产物

- `evidence_pack.json`

### 建议路径

- `datasets/processed/<case_id>/evidence_pack.json`

### 完成标准

- schema 校验通过
- 每个 view 的关键字段齐全
- Repeat Service 可直接消费该文件

---

## M1-T5 Debug Preview 与可视化

### 目标

让 M1 输出结果可人工快速审查，而不是只能阅读 JSON。

### 任务

- 输出原图 / alpha / foreground 对照图
- 输出几何信息预览图
- 输出质量评分摘要
- 定义 preview 文件命名规范

### 产物

- preview 图集
- 调试摘要

### 建议路径

- `datasets/processed/<case_id>/previews/`

### 完成标准

- 任意 case 的 Evidence Pack 可被肉眼快速检查
- 失败样本可定位在 preprocessing 或 geometry 阶段
- 预览输出命名一致、可批量查看

---

## M1-T6 Review State 初版接入

### 目标

在 M1 阶段就建立明确状态机，确保失败样本进入显式流转。

### 任务

定义并接入至少以下状态：

- `NEED_MORE_INPUT`
- `ENGINEER_REVIEW`

同时定义：

- Evidence Pack 层面的失败原因分类
- `review_state.json` 写入逻辑
- 初版状态判定规则

### 产物

- 初版 `review_state.json`
- Evidence Pack 层失败分类规则

### 建议路径

- `services/review_service/`
- `datasets/processed/<case_id>/review_state.json`

### 完成标准

- 失败 case 有明确状态和原因
- 无 silent fail、无空状态漂移

---

## M1-T7 Batch Runner 与回归入口

### 目标

让 M1 能批量跑 benchmark，而不是逐个手点验证。

### 任务

- 读取 benchmark 列表
- 批量跑 intake → evidence pack
- 汇总成功/失败统计
- 输出运行报告

### 产物

- batch runner
- 运行报告
- benchmark 批跑入口

### 建议路径

- `pipelines/build_evidence_pack/`
- `evaluations/perception/`

### 完成标准

- benchmark 最小集可一键跑完
- 报告中能看见每个 case 的阶段性结果与失败位置

---

## 6. 依赖关系


M0-T1 -> M0-T2 -> M0-T3 -> M0-T4 -> M0-T5 -> M0-T6
M0 完成后进入：
M1-T1 + M1-T2 + M1-T3 -> M1-T4 -> M1-T5 + M1-T6 -> M1-T7

## 7. 输入与输出边界

### 7.1 M0 输出

M0 结束时，必须已经具备：

* 新仓库主干目录
* schema v1
* 合法 JSON 示例
* case 组织规范
* benchmark 最小集
* walking skeleton

### 7.2 M1 输出

M1 结束时，必须已经具备：

* intake service 最小版
* preprocessing service 最小版
* geometry service 最小版
* `evidence_pack.json`
* `review_state.json`
* debug previews
* batch runner

---

## 8. 退出条件

## 8.1 M0 退出条件

满足以下条件才允许进入 M1：

* schema v1 冻结
* case 规范冻结
* benchmark loader 可用
* walking skeleton 可跑通

## 8.2 M1 退出条件

满足以下条件才允许进入 M2：

* 3 个真实 case 可稳定生成 `evidence_pack.json`
* 至少 1 个失败 case 可进入明确 review 状态
* preview 可人工检查
* 输出结构已可直接作为 Repeat / Reconstruction 输入

---

## 9. 当前阶段禁止事项

当前阶段禁止以下行为：

1. 抢跑 Repeat / Reconstruction 的复杂实现
2. 提前实现方案 B 检索增强
3. 提前实现复杂前端交互
4. 抢跑复杂编译策略
5. 直接把实验脚本接入主链
6. 在 schema 未冻结前大量写业务代码
7. 在无 benchmark 的情况下主观判断“基本可用”

---

## 10. 验收建议

M0 / M1 验收采用以下方式：

### M0 验收

* 检查目录与文档是否齐全
* 检查 schema 与示例 JSON 是否可通过校验
* 检查 walking skeleton 是否真能跑通

### M1 验收

* 选取 3 个真实 case 跑完整 M1
* 选取 1 个失败 case 验证 `review_state.json`
* 人工查看 preview，确认 preprocessing / geometry 结果可审查
* 检查 batch runner 是否能汇总结果

---

## 11. 下一阶段入口

M0 / M1 完成后，进入：

* `Milestone 2：离散周期假设 + Pattern IR 初版`

M2 的详细执行计划将单独成文，不与本文混写。

