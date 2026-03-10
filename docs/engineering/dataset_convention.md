# 数据组织与 case 约定

（在此编写数据工程与研发协作规范。）
## 1. 数据组织与 case 约定

## 1.1 case 目录建议

```text
datasets/
  raw/
    CASE_000123/
      case_meta.json
      panorama_01.jpg
      core_01.jpg
      hem_01.jpg
      target.dst
  processed/
    CASE_000123/
      evidence_pack.json
      pattern_ir.v1.json
      review_state.json
      semantic_ir.v1.json
      stitch_plan_ir.v1.json
      previews/
      debug/
  annotations/
    CASE_000123/
      gt_repeat.json
      gt_regions.json
      gt_panel.json
  benchmark/
    perception_split.json
    reconstruction_split.json
    compiler_split.json
```

## 1.2 `case_meta.json` 最小字段

`case_id` 由目录名唯一确定（例如 `datasets/raw/CASE_000123/`），**不再要求在 `case_meta.json` 里重复写一遍**，可以视为可选字段。

建议的最小字段：

* `has_hem`
* `panel_height`
* `needle_pitch_cm`
* `view_roles`
* `linked_dst_path`
* `annotation_status`
* `notes`

---