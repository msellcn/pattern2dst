# intake_service

## 职责

- 接收用户上传与参数。
- 判断必要输入是否齐备。
- 判断图像角色是否合理。
- 建立 case id 与原始元数据。

## 输入

- 原始图片
- `panel_height`
- `needle_pitch_cm`
- `has_hem`

## 输出

- `case_meta.json`
- 原始文件归档
- 初始 `review_state`

## 不负责

- 不负责图像算法。
- 不负责 period 识别。
- 不负责 stitch 语义。
