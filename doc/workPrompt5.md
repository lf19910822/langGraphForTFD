# 当前已有工作内容

本阶段已经在前几轮骨架、基础层、节点层、主流程闭环的基础上，继续完成了 `checkpoint/save-resume` 和 `CLI` 入口。当前项目已经具备一条从输入代码到最终报告、并支持按节点保存和恢复状态的 mock-friendly 工作流。

## 1. 已完成的基础层

以下基础文件已经实现：

- [app/state.py](/D:/ASTUDY2/works/TFD/ragService/app/state.py)
- [app/schemas.py](/D:/ASTUDY2/works/TFD/ragService/app/schemas.py)
- [app/logger.py](/D:/ASTUDY2/works/TFD/ragService/app/logger.py)
- [app/config.py](/D:/ASTUDY2/works/TFD/ragService/app/config.py)
- [app/tools/base.py](/D:/ASTUDY2/works/TFD/ragService/app/tools/base.py)

当前已具备的基础能力：

- `WorkflowState` 及相关状态模型
- 工具输入输出的 Pydantic Schema
- JSONL 结构化日志
- 工具统一安全调用入口 `safe_invoke_tool(...)`
- 非法参数拒绝执行与结构化错误返回
- mock mode 配置读取能力

## 2. 已完成的工具层

以下工具文件已经具备最小可运行实现：

- [app/tools/static_analyzer.py](/D:/ASTUDY2/works/TFD/ragService/app/tools/static_analyzer.py)
- [app/tools/bug_locator.py](/D:/ASTUDY2/works/TFD/ragService/app/tools/bug_locator.py)
- [app/tools/security_scanner.py](/D:/ASTUDY2/works/TFD/ragService/app/tools/security_scanner.py)
- [app/tools/patch_applier.py](/D:/ASTUDY2/works/TFD/ragService/app/tools/patch_applier.py)
- [app/tools/test_generator.py](/D:/ASTUDY2/works/TFD/ragService/app/tools/test_generator.py)
- [app/tools/test_runner.py](/D:/ASTUDY2/works/TFD/ragService/app/tools/test_runner.py)

当前能力包括：

- 静态分析占位实现
- Bug 定位占位实现
- 安全扫描占位实现
- 补丁应用占位实现
- 测试模板生成
- mock mode 测试执行

## 3. 已完成的 Agent 层

以下 agent 文件已经实现：

- [app/agents/llm_client.py](/D:/ASTUDY2/works/TFD/ragService/app/agents/llm_client.py)
- [app/agents/repair_agent.py](/D:/ASTUDY2/works/TFD/ragService/app/agents/repair_agent.py)
- [app/agents/report_agent.py](/D:/ASTUDY2/works/TFD/ragService/app/agents/report_agent.py)

当前能力：

- `LLMClient` 支持 mock mode
- `RepairAgent` 可生成修复方案与补丁占位内容
- `ReportAgent` 可组装最终 Markdown 报告

## 4. 已完成的节点层

当前已实现以下节点：

- [app/nodes/analyze_code.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/analyze_code.py)
- [app/nodes/locate_bug.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/locate_bug.py)
- [app/nodes/security_scan.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/security_scan.py)
- [app/nodes/merge_findings.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/merge_findings.py)
- [app/nodes/propose_fix.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/propose_fix.py)
- [app/nodes/human_review.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/human_review.py)
- [app/nodes/apply_fix.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/apply_fix.py)
- [app/nodes/generate_tests.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/generate_tests.py)
- [app/nodes/run_tests.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/run_tests.py)
- [app/nodes/decide_next_step.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/decide_next_step.py)
- [app/nodes/generate_report.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/generate_report.py)

当前状态：

- 节点职责基本单一
- 节点按字段更新状态
- 节点执行后输出结构化 JSON 日志
- 主流程已具备修复、测试、分支判断、最终报告的闭环

## 5. 已完成的工作流与图编排

已在 [app/graph.py](/D:/ASTUDY2/works/TFD/ragService/app/graph.py) 中实现当前主流程：

- `START -> analyze_code`
- `analyze_code -> locate_bug`
- `analyze_code -> security_scan`
- `locate_bug + security_scan -> merge_findings`
- `merge_findings -> propose_fix`
- `propose_fix -> human_review`
- `approve -> apply_fix`
- `apply_fix -> generate_tests`
- `generate_tests -> run_tests`
- `run_tests -> decide_next_step`
- `decide_next_step -> generate_report`
- `failed and retry_count < 3 -> propose_fix`

当前特性：

- 已包含 fan-out / fan-in
- 已包含 Human-in-the-Loop 分支骨架
- 已包含最多 3 次重试主干
- 当环境未安装 `langgraph` 时，支持 fallback runner

## 6. 已完成的 checkpoint 与 resume

已实现：

- [app/utils/checkpoints.py](/D:/ASTUDY2/works/TFD/ragService/app/utils/checkpoints.py)
- [app/main.py](/D:/ASTUDY2/works/TFD/ragService/app/main.py)

当前 checkpoint 能力包括：

- 每个成功节点后保存 checkpoint
- 路径格式：
  `workspace/checkpoints/<trace_id>/<node_name>.json`
- 可读取最新 checkpoint
- 可根据最近成功节点推断恢复起点
- `--resume <trace_id>` 可从最近 checkpoint 继续执行

当前 CLI 能力包括：

- `--input`
- `--resume`
- `--decision`
- `--trace-id`

CLI 当前支持：

- 在有 `rich` 时使用更好的终端展示
- 在没有 `rich` 时自动降级为普通输出

## 7. 已完成的样例与输出产物

当前样例文件：

- [samples/buggy_code.py](/D:/ASTUDY2/works/TFD/ragService/samples/buggy_code.py)
- [samples/expected_behavior.md](/D:/ASTUDY2/works/TFD/ragService/samples/expected_behavior.md)

当前已验证可生成的产物：

- [workspace/patched/buggy_code.py](/D:/ASTUDY2/works/TFD/ragService/workspace/patched/buggy_code.py)
- [workspace/tests/test_generated.py](/D:/ASTUDY2/works/TFD/ragService/workspace/tests/test_generated.py)
- [workspace/reports/final_report.md](/D:/ASTUDY2/works/TFD/ragService/workspace/reports/final_report.md)
- [workspace/checkpoints/test-trace/generate_report.json](/D:/ASTUDY2/works/TFD/ragService/workspace/checkpoints/test-trace/generate_report.json)

## 8. 当前验证情况

目前已经验证：

- Python 源码语法通过
- 关键模块导入通过
- fallback 主流程可执行
- `python -m app.main --input ...` 可执行
- `python -m app.main --resume ...` 可执行
- checkpoint 文件可按节点落盘
- 最终报告可写入工作区
- 非法工具参数可被拒绝并记录日志

# 结合 copilot_prompt.md 的下一阶段工作

根据 [copilot_prompt.md](/D:/ASTUDY2/works/TFD/ragService/doc/copilot_prompt.md)，当前项目已经覆盖了主流程和 checkpoint 主干，但下一阶段仍有几项关键要求没有补齐，主要集中在“超时降级、真实交互、文档补全”。

## 第一阶段：实现 timeout 与 degraded mode

这是下一阶段最应该优先补的部分。文档明确要求优先为以下节点增加超时控制：

- `propose_fix`
- `generate_tests`
- `run_tests`

超时后的要求：

- 日志记录 `status = "timeout"`
- 写入 fallback 内容
- 工作流继续执行
- 在日志中标记 `degraded`

建议实现：

- [app/utils/timeout.py](/D:/ASTUDY2/works/TFD/ragService/app/utils/timeout.py)
- 修改 [app/nodes/propose_fix.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/propose_fix.py)
- 修改 [app/nodes/generate_tests.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/generate_tests.py)
- 修改 [app/nodes/run_tests.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/run_tests.py)

## 第二阶段：强化 Human-in-the-Loop

当前 `human_review` 还是 mock 自动决策，不够贴近文档要求。下一阶段建议改成更真实的 CLI 交互：

- 输入 `approve` 继续
- 输入 `reject` 返回 `propose_fix` 或直接结束
- reject 时允许附加意见供下一轮修复参考

建议修改：

- [app/nodes/human_review.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/human_review.py)
- [app/main.py](/D:/ASTUDY2/works/TFD/ragService/app/main.py)

## 第三阶段：补全 README 与架构文档

目前代码主干已经比较完整，下一阶段应开始整理正式交付材料：

- [README.md](/D:/ASTUDY2/works/TFD/ragService/README.md)
- [docs/architecture.md](/D:/ASTUDY2/works/TFD/ragService/docs/architecture.md)
- [docs/flowchart.md](/D:/ASTUDY2/works/TFD/ragService/docs/flowchart.md)

文档中应重点说明：

- 项目简介
- 架构说明
- 环境准备
- 安装方式
- 运行方式
- Human-in-the-Loop 演示方式
- 工具防幻觉说明
- checkpoint 恢复说明
- 日志说明
- Mermaid 流程图

## 第四阶段：增强真实执行能力

如果之后还要继续完善项目，可以再考虑：

- 真实 pytest 执行替代纯 mock
- 更真实的 patch 应用逻辑
- 更完整的测试生成逻辑
- 更真实的 LLM 接入
- 更清晰的失败报告

这部分不是下一轮第一优先级，但会提高完成度。

# 推荐下一轮开发顺序

建议下一轮按这个顺序推进：

1. 先实现 `timeout.py`
2. 再给 `propose_fix`、`generate_tests`、`run_tests` 加 timeout/degraded mode
3. 再改造 `human_review` 为更真实的 CLI 交互
4. 最后补 `README.md` 和 `docs/architecture.md`

# 建议下一会话的直接指令

如果下一会话继续开发，建议直接使用这句：

“请基于当前代码，优先实现 `timeout.py`，并为 `propose_fix`、`generate_tests`、`run_tests` 增加 timeout/degraded mode，再把 `human_review` 改成更接近文档要求的 CLI 交互，先不用追求真实 LLM。”
