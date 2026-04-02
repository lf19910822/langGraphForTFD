# 当前已有工作内容

本阶段已经在项目骨架基础上完成了第一批可运行的基础能力，主要覆盖“状态模型、Schema 校验、结构化日志、工具统一入口、前 6 个核心节点、主图主干”。

## 1. 已完成的基础层

已实现以下基础文件：

- [app/state.py](/D:/ASTUDY2/works/TFD/ragService/app/state.py)
- [app/schemas.py](/D:/ASTUDY2/works/TFD/ragService/app/schemas.py)
- [app/logger.py](/D:/ASTUDY2/works/TFD/ragService/app/logger.py)
- [app/config.py](/D:/ASTUDY2/works/TFD/ragService/app/config.py)
- [app/tools/base.py](/D:/ASTUDY2/works/TFD/ragService/app/tools/base.py)

当前基础层能力包括：

- `WorkflowState` 及相关状态类型
- 工具输入输出的 Pydantic Schema
- JSONL 结构化日志
- 工具统一安全调用入口 `safe_invoke_tool(...)`
- 非法参数拒绝执行并写日志
- mock mode 配置基础能力

## 2. 已完成的工具层

以下工具文件已具备最小可运行实现：

- [app/tools/static_analyzer.py](/D:/ASTUDY2/works/TFD/ragService/app/tools/static_analyzer.py)
- [app/tools/bug_locator.py](/D:/ASTUDY2/works/TFD/ragService/app/tools/bug_locator.py)
- [app/tools/security_scanner.py](/D:/ASTUDY2/works/TFD/ragService/app/tools/security_scanner.py)
- [app/tools/patch_applier.py](/D:/ASTUDY2/works/TFD/ragService/app/tools/patch_applier.py)
- [app/tools/test_generator.py](/D:/ASTUDY2/works/TFD/ragService/app/tools/test_generator.py)
- [app/tools/test_runner.py](/D:/ASTUDY2/works/TFD/ragService/app/tools/test_runner.py)

当前状态：

- 已能执行基础分析、Bug 定位、安全扫描、补丁写出、测试模板生成、测试执行
- 逻辑仍是轻量占位实现，不是最终完整业务版本

## 3. 已完成的 Agent 层

已补充以下 agent 文件：

- [app/agents/llm_client.py](/D:/ASTUDY2/works/TFD/ragService/app/agents/llm_client.py)
- [app/agents/repair_agent.py](/D:/ASTUDY2/works/TFD/ragService/app/agents/repair_agent.py)

当前能力：

- `LLMClient` 支持 mock mode
- `RepairAgent` 可基于 `merged_findings` 生成最小修复方案和补丁文本占位内容

## 4. 已完成的节点层

已实现以下 6 个核心节点：

- [app/nodes/analyze_code.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/analyze_code.py)
- [app/nodes/locate_bug.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/locate_bug.py)
- [app/nodes/security_scan.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/security_scan.py)
- [app/nodes/merge_findings.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/merge_findings.py)
- [app/nodes/propose_fix.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/propose_fix.py)
- [app/nodes/human_review.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/human_review.py)

这些节点当前已满足：

- 节点职责单一
- 每个节点只更新自己负责的状态字段
- 每个节点执行后写结构化 JSON 日志
- `propose_fix` 具备 mock-friendly 修复提案能力
- `human_review` 具备最小 mock 审核逻辑

## 5. 已完成的工作流主干

已在 [app/graph.py](/D:/ASTUDY2/works/TFD/ragService/app/graph.py) 中实现主流程主干：

- `START -> analyze_code`
- `analyze_code -> locate_bug`
- `analyze_code -> security_scan`
- `locate_bug + security_scan -> merge_findings`
- `merge_findings -> propose_fix`
- `propose_fix -> human_review`

当前特性：

- 已表达 fan-out / fan-in 主干结构
- 已实现 `human_review` 后的条件分支
- 当环境未安装 `langgraph` 时，提供了 fallback runner，便于当前环境继续演示

## 6. 已完成的样例输入

已补充：

- [samples/buggy_code.py](/D:/ASTUDY2/works/TFD/ragService/samples/buggy_code.py)
- [samples/expected_behavior.md](/D:/ASTUDY2/works/TFD/ragService/samples/expected_behavior.md)

当前样例包含：

- 除零风险
- `eval` 使用

便于后续演示：

- static analysis
- bug location
- security scan
- repair proposal

## 7. 当前验证情况

已完成以下验证：

- Python 语法校验通过
- 关键模块导入通过
- 最小图执行通过
- 样例代码可产生 `analysis_summary`
- 样例代码可产生 `bug_locations`
- 样例代码可产生 `security_findings`
- `human_review` 可返回 `approve`
- 非法工具参数会被明确拒绝并写入日志

# 结合 copilot_prompt.md 的下一阶段工作

根据 [copilot_prompt.md](/D:/ASTUDY2/works/TFD/ragService/doc/copilot_prompt.md) 的要求，下一阶段的重点应该从“前半段流程主干”推进到“完整闭环流程”。

## 第一阶段：补齐后半段核心节点

优先实现以下节点：

- [app/nodes/apply_fix.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/apply_fix.py)
- [app/nodes/generate_tests.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/generate_tests.py)
- [app/nodes/run_tests.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/run_tests.py)
- [app/nodes/decide_next_step.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/decide_next_step.py)
- [app/nodes/generate_report.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/generate_report.py)

需要遵守的职责边界：

- `apply_fix`
  只负责应用补丁并更新工作区文件
- `generate_tests`
  只负责写 `generated_tests`
- `run_tests`
  只负责写 `test_results` 和 `validation_passed`
- `decide_next_step`
  只负责条件分支判断，不直接改业务字段
- `generate_report`
  只负责生成 `final_report`

## 第二阶段：把后半段节点接入图

在 [app/graph.py](/D:/ASTUDY2/works/TFD/ragService/app/graph.py) 中继续补齐完整流程：

- `human_review -> approve -> apply_fix`
- `apply_fix -> generate_tests`
- `generate_tests -> run_tests`
- `run_tests -> decide_next_step`
- `decide_next_step -> generate_report`

并补齐失败重试路径：

- `failed and retry_count < 3 -> propose_fix`
- `failed and retry_count >= 3 -> generate_report`

这是 `copilot_prompt.md` 中的硬性要求，下一阶段必须实现。

## 第三阶段：实现最大 3 次重试控制

按照文档要求，需要保证：

- 最大重试次数固定为 3
- 测试失败时可重新进入 `propose_fix`
- 超过上限后必须结束并产出失败报告

这一逻辑应主要落在：

- [app/nodes/decide_next_step.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/decide_next_step.py)
- [app/graph.py](/D:/ASTUDY2/works/TFD/ragService/app/graph.py)

## 第四阶段：实现 checkpoint 和 resume

按照 `copilot_prompt.md`，下一阶段应开始补：

- 每个成功节点后保存 checkpoint
- 路径格式：`workspace/checkpoints/<trace_id>/<node>.json`
- CLI 支持 `--resume <trace_id>`

建议实现位置：

- [app/utils/checkpoints.py](/D:/ASTUDY2/works/TFD/ragService/app/utils/checkpoints.py)
- [app/main.py](/D:/ASTUDY2/works/TFD/ragService/app/main.py)

## 第五阶段：加入 timeout 和 degraded mode

文档明确要求优先对以下节点增加超时控制：

- `propose_fix`
- `generate_tests`
- `run_tests`

超时后需要：

- 记录 `status = "timeout"`
- 输出 fallback 内容
- 工作流继续执行
- 日志标记 `degraded`

建议实现位置：

- [app/utils/timeout.py](/D:/ASTUDY2/works/TFD/ragService/app/utils/timeout.py)
- 相关节点文件

## 第六阶段：补全 CLI 和文档

后续还需要完善：

- [app/main.py](/D:/ASTUDY2/works/TFD/ragService/app/main.py)
- [README.md](/D:/ASTUDY2/works/TFD/ragService/README.md)
- [docs/architecture.md](/D:/ASTUDY2/works/TFD/ragService/docs/architecture.md)
- [docs/flowchart.md](/D:/ASTUDY2/works/TFD/ragService/docs/flowchart.md)

其中 CLI 至少需要支持：

- `python -m app.main --input samples/buggy_code.py`
- `python -m app.main --resume <trace_id>`

# 推荐下一轮开发顺序

最合理的下一轮开发顺序是：

1. 先实现 `apply_fix`
2. 再实现 `generate_tests`
3. 再实现 `run_tests`
4. 再实现 `decide_next_step`
5. 最后实现 `generate_report`
6. 然后把这些节点接入 `graph.py`

这样可以最快形成“修复 -> 生成测试 -> 跑测试 -> 判断是否重试 -> 最终报告”的完整闭环。

# 建议下一会话的直接指令

如果要在下一个会话里继续，建议直接使用这句：

“请基于当前代码，继续实现 `apply_fix`、`generate_tests`、`run_tests`、`decide_next_step`、`generate_report` 五个节点，并把它们接入 `graph.py`，完成带最多 3 次重试的完整主流程，不必先完善 README 和 CLI 文档。”
