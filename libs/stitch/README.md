# libs/stitch

## 职责

针序与 stitch 相关计算（密度、route、trim/jump 等），供 compiler/export 使用。

## 约束

不依赖 HTTP 或 case 状态。

## 输入/输出

- **输入**：Semantic IR 或 Stitch Plan 片段、profile。
- **输出**：针序、统计、校验结果等。
