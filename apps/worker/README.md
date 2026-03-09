# apps/worker/

## 职责

队列/异步任务 worker：消费任务、调用 pipelines 或 services、写回结果。

## 约束

- 任务逻辑在 pipelines/services，worker 只做调度与重试。

## 输入/输出

- **输入**：队列消息（case_id、步骤、参数）。
- **输出**：任务完成状态、写回存储或通知。
