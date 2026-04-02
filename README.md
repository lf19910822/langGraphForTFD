# multi_agent_code_reviewer

一个基于 LangGraph 思路设计的 Python Multi-Agent 代码审查与修复工作流项目。
已经覆盖：

- 有向图流程
- 并发分支
- 工具防幻觉
- Human-in-the-Loop
- 最多 3 次重试
- checkpoint/save-resume
- timeout/degraded mode
- 结构化日志
- 最终报告生成

**所有结果截图保存于 ./summary 文件夹下**

## 1. 项目简介

项目目标是对一份可能存在 Bug 或安全风险的 Python 文件执行自动化工作流，完成：

1. 静态分析
2. Bug 定位
3. 安全扫描
4. 结果汇总
5. 修复方案生成
6. 人工审核
7. 应用修复
8. 生成测试
9. 执行测试
10. 根据测试结果决定是否重试
11. 生成最终报告

当前版本已经实现一条 mock-friendly 闭环流程。即使没有真实大模型 API，也可以完整演示系统流程。

## 2. 架构说明

项目目录结构：

- `app/`
  主代码目录，包含 `agents/`、`nodes/`、`tools/`、`utils/`
- `docs/`
  架构文档与流程图
- `samples/`
  示例输入文件
- `workspace/`
  运行期产物目录，包含补丁、测试、日志、checkpoint、报告
- `doc/`
  过程交接文档和开发提示

核心模块：

- `app/state.py`
  定义全局 `WorkflowState`
- `app/schemas.py`
  定义工具层 Pydantic Schema
- `app/tools/base.py`
  提供统一安全调用入口 `safe_invoke_tool(...)`
- `app/graph.py`
  编排主流程，并在未安装 `langgraph` 时提供 fallback runner
- `app/main.py`
  CLI 入口，支持运行、resume、人工审核、timeout 演示

## 3. 环境准备

推荐环境：

- Python 3.11+
- 依赖见 [requirements.txt](/D:/ASTUDY2/works/TFD/ragService/requirements.txt)

说明：

- 如果没有真实 OpenAI API，系统会自动退回 mock mode

## 4. 安装方式

完整安装：

```bash
pip install -r requirements.txt
```


```bash
pip install pydantic python-dotenv
```

环境变量示例见 [.env.example](/D:/ASTUDY2/works/TFD/ragService/.env.example)：

```env
OPENAI_API_KEY=
OPENAI_BASE_URL=
MODEL_NAME=gpt-4o-mini
```

如果 `OPENAI_API_KEY` 未配置，系统会自动启用 mock mode。

## 5. 运行方式

正常运行：

```bash
python -m app.main --input samples/buggy_code.py
```

指定 trace id：

```bash
python -m app.main --input samples/buggy_code.py --trace-id demo-trace
```

从最近 checkpoint 恢复：

```bash
python -m app.main --resume demo-trace
```

启用交互式人工审核：

```bash
python -m app.main --input samples/buggy_code.py --interactive-review
```

直接指定人工审核结论：

```bash
python -m app.main --input samples/buggy_code.py --decision approve
```

传入审核备注：

```bash
python -m app.main --input samples/buggy_code.py --decision reject --comment "请重新考虑安全修复策略"
```

## 6. Human-in-the-Loop 演示说明

当前 `human_review` 节点支持两种模式：

- 参数式审核
  使用 `--decision approve` 或 `--decision reject`
- 交互式审核
  使用 `--interactive-review`，终端手动输入 `approve` 或 `reject`

当前实现已经满足“有人工确认节点”的要求，并可用于截图演示。

推荐截图命令：

```bash
python -m app.main --input samples/buggy_code.py --trace-id human-demo --interactive-review
```

## 7. 工具幻觉防控测试说明

项目已实现基础版工具防幻觉控制：

- 所有工具调用先经过 Pydantic Schema 校验
- 非法参数直接拒绝执行
- 返回结构化错误对象
- 将拒绝事件写入结构化日志

统一入口位于：

- [base.py](/D:/ASTUDY2/works/TFD/ragService/app/tools/base.py)

可直接演示的防幻觉测试：

```bash
python -m app.demo_tool_guardrail
```

该演示会主动构造非法参数，验证系统在工具执行前拒绝：

- `patch_applier` 空路径
- `security_scanner` 空路径
- `test_runner` 传入目录而不是文件

对应日志文件：

```text
workspace/logs/run-tool-guardrail-demo.jsonl
```

## 8. Checkpoint 恢复说明

每个成功节点执行后，都会保存 checkpoint：

```text
workspace/checkpoints/<trace_id>/<node_name>.json
```

恢复方式：

```bash
python -m app.main --resume <trace_id>
```

恢复逻辑会读取最近成功节点的状态，并从下一个节点继续执行。

## 9. Timeout 与 Degraded Mode 说明

当前以下节点已经支持 timeout/degraded mode：

- `propose_fix`
- `generate_tests`
- `run_tests`

超时后的行为：

- 返回 fallback 内容
- 记录 `status = "timeout"`
- 标记 `degraded = true`
- 工作流继续执行


## 10. 日志说明

节点日志和工具日志统一写入：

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

此外，当前还增加了并发证据日志：

- `event_type = "parallel_block"`
- `nodes`
- `overlap_ms`

## 11. 并发执行说明

当前已经实现了至少两个节点的并发执行：

- `locate_bug`
- `security_scan`

这两个节点在 fallback runner 中使用线程池并发执行，并写入并发证据：

- 日志文件：
  `workspace/logs/run-parallel-proof.jsonl`
- checkpoint 中的并发证据：
  `workspace/checkpoints/parallel-proof/merge_findings.json`

推荐演示命令：

```bash
python -m app.main --input samples/buggy_code.py --trace-id parallel-proof
```

## 12. 项目流程图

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


## 13. 相关文档

- [architecture.md](/D:/ASTUDY2/works/TFD/ragService/docs/architecture.md)
- [flowchart.md](/D:/ASTUDY2/works/TFD/ragService/docs/flowchart.md)
- [copilot_prompt.md](/D:/ASTUDY2/works/TFD/ragService/doc/copilot_prompt.md)
