# Architecture

## 1. 需求概览

本项目用于构建一个可演示的 Python 多 Agent 工作流，目标是围绕一份可能存在 Bug 或安全风险的 Python 文件，完成分析、修复、测试、重试和报告生成。设计核心不是线性脚本，而是带条件分支和并行结构的有向图流程。

当前实现重点包括：

- fan-out / fan-in 流程结构
- Human-in-the-Loop
- 工具层 Schema 防幻觉
- 最多 3 次重试
- checkpoint/save-resume
- timeout/degraded mode
- 结构化日志

## 2. 节点说明

当前主流程节点如下：

- `analyze_code`
  读取输入文件，生成静态分析摘要，写入 `analysis_summary`
- `locate_bug`
  定位潜在 Bug，写入 `bug_locations`
- `security_scan`
  扫描安全问题，写入 `security_findings`
- `merge_findings`
  汇总分析结果，写入 `merged_findings`
- `propose_fix`
  生成修复方案和补丁文本，写入 `fix_plan` 和 `patch_text`
- `human_review`
  执行人工审核，写入 `human_decision`
- `apply_fix`
  将补丁应用到工作区文件，更新 `working_file`
- `generate_tests`
  生成测试内容，写入 `generated_tests`
- `run_tests`
  执行测试，写入 `test_results` 和 `validation_passed`
- `decide_next_step`
  根据测试结果和重试次数决定下一步
- `generate_report`
  生成最终 Markdown 报告，写入 `final_report`

## 3. 状态字段说明

主状态对象定义在 [state.py](/D:/ASTUDY2/works/TFD/ragService/app/state.py) 中，核心字段包括：

- `trace_id`
  本次工作流的唯一标识
- `input_file`
  输入文件路径
- `working_file`
  工作区中的当前文件路径
- `analysis_summary`
  静态分析摘要
- `bug_locations`
  Bug 定位结果
- `security_findings`
  安全扫描结果
- `merged_findings`
  汇总后的上下文
- `fix_plan`
  修复方案
- `patch_text`
  补丁文本
- `human_decision`
  人工审核结论
- `generated_tests`
  生成的测试内容
- `test_results`
  测试执行结果
- `validation_passed`
  是否通过验证
- `retry_count`
  当前重试次数
- `max_retries`
  最大重试次数
- `checkpoint_path`
  最近一次 checkpoint 路径
- `degraded_mode`
  当前是否处于降级模式

## 4. 工具层 Schema 防幻觉设计

工具层统一采用 Pydantic Schema 校验输入，所有工具调用都走：

```python
safe_invoke_tool(tool_name, schema_model, payload, fn, logger=logger)
```

该设计的作用：

- 先验证输入是否合法
- 非法参数直接拒绝，不执行工具
- 返回结构化错误信息
- 记录工具级 JSON 日志
- 避免直接把未经验证的 LLM 输出当作工具参数执行

这是项目里最关键的“防幻觉执行”措施之一。

## 5. 条件分支与重试逻辑

当前分支控制包括两类：

- `human_review`
  `approve` 进入 `apply_fix`
  `reject` 返回 `propose_fix`
- `decide_next_step`
  测试通过则进入 `generate_report`
  测试失败且 `retry_count < 3` 时回到 `propose_fix`
  测试失败且 `retry_count >= 3` 时进入 `generate_report`

当前最大重试次数固定为 3，满足文档要求。

## 6. Fan-out / Fan-in 说明

并行结构体现在：

- `analyze_code` 完成后分流到
  `locate_bug`
  `security_scan`

然后由：

- `merge_findings`
  作为 fan-in 节点汇总二者结果

这是整个图结构里最核心的有向图特征。

## 7. Human-in-the-Loop 说明

当前 `human_review` 支持两种形式：

- 参数驱动
  `--decision approve/reject`
- 终端交互
  `--interactive-review`

还支持：

- `--comment`
  传入人工审核备注

当前属于轻量演示版，但已经满足“有人工确认节点”的要求。

## 8. 可观测性设计

当前可观测性主要由 JSONL 日志和 checkpoint 组成。

日志落盘位置：

```text
workspace/logs/run-<trace_id>.jsonl
```

日志字段包括：

- `trace_id`
- `node` 或 `tool_name`
- `status`
- `duration_ms`
- `input_summary`
- `output_summary`
- `retry_count`
- `timestamp`
- `degraded`

checkpoint 落盘位置：

```text
workspace/checkpoints/<trace_id>/<node_name>.json
```

这两类产物分别承担：

- 运行过程观测
- 节点状态恢复

## 9. 加分项说明

当前已经实现或具备雏形的加分项包括：

- mock-friendly 工作流
  无真实 LLM 也可演示
- checkpoint/save-resume
  支持中断恢复
- timeout/degraded mode
  超时后使用 fallback 继续流程
- CLI 演示能力
  支持超时演示、resume 演示、人工审核演示

尚未完全推进的部分：

- 真实 LangGraph 运行环境验证
- 真实 pytest 执行
- 更真实的 patch 应用逻辑
- 更完整的 LLM 调用

## 10. Mermaid 流程图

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
    I --> J{tests passed?}
    J -->|yes| K[generate_report]
    J -->|no and retry < 3| E
    J -->|no and retry >= 3| K
    K --> L[END]
```
