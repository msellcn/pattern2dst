# IR 设计

（在此编写各层 IR 设计原则与版本策略。）
## 1. IR 设计总览

新项目至少定义六类正式 IR / 数据契约。

## 1.1 Evidence Pack

### 目的

承载感知层的多图证据，不直接等于花型真值。

### 文件建议

* `evidence_pack.schema.json`
* `datasets/processed/<case_id>/evidence_pack.json`

### 最小字段

* `case_id`
* `input_params`

  * `panel_height`: `2.8m | 3.2m | 3.4m`
  * `needle_pitch_cm`: `18 | 36`
* `views[]`

  * `view_id`
  * `role`: `PANORAMA | CORE_DETAIL | HEM_DETAIL | UNKNOWN`
  * `image_path`
  * `alpha_path`
  * `fg_path`
  * `quality_scores`
  * `geometry_meta`
  * `crop_meta`
* `preprocessing_summary`
* `issues[]`
* `version`

### 说明

Evidence Pack 是后续所有推理的输入基底，但不承诺结果正确。

---

## 1.2 Pattern IR

### 目的

表达“单门幅花型重建”的结构化结果，是平台最核心的 IR。

### 文件建议

* `pattern_ir.schema.json`
* `datasets/processed/<case_id>/pattern_ir.v1.json`

### 最小字段

* `case_id`
* `panel_spec`

  * `panel_height`
  * `needle_pitch_cm`
  * `candidate_repeat_widths`
* `repeat_hypotheses[]`

  * `width_type`: `P_DIV_3 | P_DIV_2 | P | P_X2 | P_X3`
  * `score_total`
  * `score_breakdown`
  * `supporting_views`
* `regions[]`

  * `region_id`
  * `region_type`: `BODY | HEM | EMPTY | UNCERTAIN`
  * `boundary`
  * `confidence`
* `fragments[]`

  * `fragment_id`
  * `source_view_ids`
  * `contour`
  * `feature_summary`
  * `confidence`
* `instances[]`

  * `instance_id`
  * `member_fragment_ids`
  * `transform_to_canonical`
  * `confidence`
* `canonical_panel`

  * `panel_bbox`
  * `panel_boundary`
  * `anchor_points`
  * `motif_groups`
* `uncertainty_map`
* `review_flags[]`
* `provenance`
* `version`

### 说明

Pattern IR 必须可被用户和工程师修改，且修改后仍可继续编译。

---

## 1.3 Review State

### 目的

表达 case 当前处于自动通过、待用户确认、待工程师接管等流程状态。

### 文件建议

* `review_state.schema.json`
* `datasets/processed/<case_id>/review_state.json`

### 最小字段

* `case_id`
* `status`: `AUTO_PASS | USER_REVIEW | ENGINEER_REVIEW | APPROVED | REJECTED | NEED_MORE_INPUT`
* `blocking_reasons[]`
* `confidence_summary`
* `required_actions[]`
* `assigned_to`
* `history[]`
* `version`

---

## 1.4 Embroidery Semantic IR

### 目的

把图形结构转为工艺语义对象，仍然不是最终 stitch 点序列。

### 文件建议

* `semantic_ir.schema.json`
* `datasets/processed/<case_id>/semantic_ir.v1.json`

### 最小字段

* `case_id`
* `object_groups[]`

  * `group_id`
  * `shape_ref`
  * `semantic_type`: `RUN | SATIN | FILL | RADIAL_FILL | BORDER | HOLE`
  * `layer_order`
  * `guide`
  * `center`
  * `angle_policy`
  * `underlay_policy`
  * `compensation_policy`
* `routing_hints`
* `global_policies`
* `provenance`
* `version`

### 说明

这一层要承接“花心先绣、再辐射绣”等工艺共识。

---

## 1.5 Stitch Plan IR

### 目的

表达接近编译产物的对象级走线计划，是导出 DST 的直接输入。

### 文件建议

* `stitch_plan_ir.schema.json`
* `datasets/processed/<case_id>/stitch_plan_ir.v1.json`

### 最小字段

* `case_id`
* `machine_profile_ref`
* `objects[]`

  * `object_id`
  * `semantic_ref`
  * `stitch_type`
  * `start_point`
  * `end_point`
  * `density`
  * `row_spacing`
  * `stitch_length`
  * `angle`
  * `underlay`
  * `pull_compensation`
  * `trim_policy`
* `route_order[]`
* `estimated_metrics`
* `validation_flags[]`
* `version`

---

## 1.6 Machine Profile

### 目的

承载机型、工艺偏好、默认编译参数，不与具体 case 混杂。

### 文件建议

* `machine_profile.schema.json`
* `configs/machine_profiles/*.json`

### 最小字段

* `profile_id`
* `machine_brand`
* `machine_model`
* `needle_pitch_cm`
* `default_density`
* `default_underlay_rules`
* `jump_trim_rules`
* `tie_in_out_rules`
* `max_stitch_constraints`
* `notes`
* `version`

---