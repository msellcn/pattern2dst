# 检索先验方案

（方案 B 检索接入与先验设计。）
## 1. 方案 B（检索辅助）预留接入点

虽然当前先做方案 D，但仓库必须预留方案 B 的插槽，避免后续重新拆架构。

## 1.1 接入位置

建议放在：

* `retrieval_service/`
* `docs/algorithms/retrieval_prior_plan.md`
* `experiments/retrieval/`

## 1.2 用途边界

检索不直接替代重建，而作为：

* 候选周期 prior
* 相似花型 family 提示
* 下摆结构候选
* semantic 默认模板候选

## 1.3 禁忌

不要让检索结果直接当真值覆盖 Pattern IR。

---