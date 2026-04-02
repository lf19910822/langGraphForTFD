# Flowchart

## 主流程图

```mermaid
flowchart TD
    A[START] --> B[analyze_code]
    B --> C1[locate_bug]
    B --> C2[security_scan]
    C1 --> D[merge_findings]
    C2 --> D
    D --> E[propose_fix]
    E --> F[human_review]
    F -->|approve| G[apply_fix]
    F -->|reject| E
    G --> H[generate_tests]
    H --> I[run_tests]
    I --> J[decide_next_step]
    J -->|passed| K[generate_report]
    J -->|retry < 3| E
    J -->|retry >= 3| K
    K --> L[END]
```

## Fan-out / Fan-in 说明

关键并行结构：

- `analyze_code` 后分流到 `locate_bug`
- `analyze_code` 后分流到 `security_scan`
- 二者在 `merge_findings` 汇聚

这是该项目最明确的图结构特征，也是区别于普通线性脚本的关键点。

## Human Review 分支

人工审核节点在 `propose_fix` 之后：

- `approve`
  继续进入 `apply_fix`
- `reject`
  返回 `propose_fix`

当前既支持参数式决策，也支持交互式终端输入。

## 重试与终止条件

测试阶段后的分支如下：

- 测试通过
  进入 `generate_report`
- 测试失败且 `retry_count < 3`
  回到 `propose_fix`
- 测试失败且 `retry_count >= 3`
  直接进入 `generate_report`

## 演示路径建议

推荐演示顺序：

1. 正常运行 mock 流程
2. 演示 `human_review`
3. 演示 `--resume <trace_id>`
4. 演示 `--force-timeout-node`
5. 展示最终报告、日志和 checkpoint
