# 运行时数据流

（在此编写运行时数据流与关键数据结构传递。）
## 1. 核心运行主线

```text
用户上传多图 + 参数
  -> intake_service 建立 case
  -> preprocessing_service 生成清洗图与 alpha
  -> geometry_service 做几何归一化
  -> repeat_service 在 {P/3, P/2, P, 2P, 3P} 上做候选评分
  -> reconstruction_service 形成 Pattern IR 候选
  -> review_service 判定 AUTO_PASS / USER_REVIEW / ENGINEER_REVIEW
  -> editor_service 支持用户或工程师修正 Pattern IR
  -> semantic_service 派生 Embroidery Semantic IR
  -> compiler_service 生成 Stitch Plan IR
  -> export_service 导出 DST + 预览
```