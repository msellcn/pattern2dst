# libs/reconstruction

## 职责

片段/实例重建底层（对齐、共识、轮廓合并等），供 reconstruction_service 调用。

## 约束

不感知 review 或 stitch，只做几何与结构。

## 输入/输出

- **输入**：fragments、几何信息、假设。
- **输出**：instance、panel 几何与拓扑。
