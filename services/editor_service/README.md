# editor_service

## 职责

- 用户有限编辑、工程师高级编辑。
- 所有修改以 patch 形式落在 IR 上。

## 用户侧建议开放操作

- 选择周期候选
- 调整主体 / 下摆分界
- 删除误检 fragment
- 合并 / 拆分 instance
- 标记缺失区域
- 在候选方案中切换

## 工程师侧附加操作

- 精修 contour
- 修正 guide / center / layer order
- 外部 round-trip 回写

## 输入/输出

- **输入**：当前 IR、编辑指令、权限角色。
- **输出**：更新后的 IR（或 patch）。
