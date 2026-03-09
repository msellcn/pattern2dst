# datasets/processed

## 职责

预处理与几何归一化后的数据，按 case 组织。

## 约束

与 raw 通过 case id 关联，格式符合下游 pipeline 约定。

## 输入/输出

- **输入**：preprocessing/geometry 输出。
- **输出**：清洗后图像与 meta，供 repeat/reconstruction 使用。
