# libs/

## 职责

- **无状态、可复用、可测试的底层能力**。
- 被 services、pipelines、evaluations、tools 调用。

## 原则

- **不感知** HTTP、数据库、页面状态。
- **不绑定**具体样本目录或 case id。
- **只做**通用能力：图像处理、图结构、IR 序列化、度量、可视化。

## 子目录

| 目录 | 用途 |
|------|------|
| `image_ops/` | 图像处理基础操作 |
| `alpha_ops/` | alpha/前景相关操作 |
| `geometry/` | 几何变换与归一化算法 |
| `feature_extractors/` | 特征提取 |
| `repeat/` | 周期检测与评分底层 |
| `graph/` | 图结构与算法 |
| `reconstruction/` | 片段/实例重建底层 |
| `ir/` | IR 序列化、校验、版本 |
| `stitch/` | 针序与 stitch 相关计算 |
| `dst/` | DST 格式读写 |
| `metrics/` | 评测指标计算 |
| `visualization/` | 可视化与调试绘图 |

## 输入/输出

- **输入**：数据结构与路径/缓冲区，无业务会话依赖。
- **输出**：计算结果、文件或内存结构；无副作用或可配置。
