# preprocessing_service

## 职责

- 调用 BRIA-RMBG 或其他前景提纯器。
- 生成 alpha / foreground。
- 修补 alpha 缺陷。
- 输出质量分数。

## 输入

- 原图

## 输出

- alpha 图
- foreground 图
- preprocessing summary

## 不负责

- 不负责几何归一化。
- 不负责确定哪一部分是 hem。
