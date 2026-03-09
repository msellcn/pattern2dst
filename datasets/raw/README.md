# datasets/raw

## 职责

存放原始上传与未加工数据，按 case 组织。

## 约束

须有 case 元数据对应，不依赖文件名语义推断。

## 输入/输出

- **输入**：用户上传、导入脚本输出。
- **输出**：原始文件与 case_meta 等，供 intake/preprocessing 使用。
