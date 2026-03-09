# geometry_service

## 职责

- 透视校正。
- 估计垂直方向与参考边界。
- 将多图归一到统一 canonical 坐标系。

## 输入

- 清洗后的前景图、alpha 图

## 输出

- view geometry meta
- 归一化图像/坐标变换

## 不负责

- 不负责 stitch 编译。
- 不直接输出 repeat 真值。
