# repeat_service

## 职责

- 围绕 `{P/3, P/2, P, 2P, 3P}` 做离散候选评分。
- 综合多图信息给出 top-k 假设。

## 输入

- geometry-normalized views
- 用户参数 `needle_pitch_cm`

## 输出

- `repeat_hypotheses[]`

## 评分维度建议

- 自相似重复得分
- 多图一致性得分
- 轮廓/纹理重复得分
- 边缘裁剪惩罚
- 下摆支持度
- 可解释性得分

## 不负责

- 不直接决定最终 panel contour。
