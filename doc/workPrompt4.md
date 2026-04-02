# 当前已有工作内容

本阶段已经在前期骨架、基础层、前半段节点和主图主干的基础上，进一步完成了“后半段节点 + 完整闭环流程”的实现。当前项目已经具备从输入代码分析到最终报告生成的一条 mock-friendly 主流程。

## 1. 已完成的基础层

以下基础文件已经实现：

- [app/state.py](/D:/ASTUDY2/works/TFD/ragService/app/state.py)
- [app/schemas.py](/D:/ASTUDY2/works/TFD/ragService/app/schemas.py)
- [app/logger.py](/D:/ASTUDY2/works/TFD/ragService/app/logger.py)
- [app/config.py](/D:/ASTUDY2/works/TFD/ragService/app/config.py)
- [app/tools/base.py](/D:/ASTUDY2/works/TFD/ragService/app/tools/base.py)

当前这些基础模块已经提供：

- `WorkflowState` 和相关 TypedDict 状态结构
- 工具输入输出的 Pydantic Schema
- JSONL 结构化日志
- 工具统一安全调用入口 `safe_invoke_tool(...)`
- 非法参数拒绝执行和结构化错误返回
- 基础 mock mode 配置读取能力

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
- pytest 测试模板生成
- mock mode 测试执行

## 3. 已完成的 Agent 层

当前已实现：

- [app/agents/llm_client.py](/D:/ASTUDY2/works/TFD/ragService/app/agents/llm_client.py)
- [app/agents/repair_agent.py](/D:/ASTUDY2/works/TFD/ragService/app/agents/repair_agent.py)
- [app/agents/report_agent.py](/D:/ASTUDY2/works/TFD/ragService/app/agents/report_agent.py)

当前能力：

- `LLMClient` 支持 mock mode
- `RepairAgent` 可基于 `merged_findings` 生成修复方案和补丁占位文本
- `ReportAgent` 可根据当前状态拼装最终 Markdown 报告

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

- 每个节点职责基本单一
- 各节点只更新各自负责的核心状态字段
- 节点执行后会写结构化 JSON 日志
- 主流程已具备修复、测试、判断、报告的闭环

## 5. 已完成的工作流主图

已在 [app/graph.py](/D:/ASTUDY2/works/TFD/ragService/app/graph.py) 中实现当前版本主流程：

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

- 已包含 fan-out / fan-in 结构
- 已包含人工确认分支
- 已包含最大 3 次重试的主干控制
- 当环境未安装 `langgraph` 时，支持 fallback runner

## 6. 已完成的样例与产物

当前样例文件：

- [samples/buggy_code.py](/D:/ASTUDY2/works/TFD/ragService/samples/buggy_code.py)
- [samples/expected_behavior.md](/D:/ASTUDY2/works/TFD/ragService/samples/expected_behavior.md)

当前运行产物模板已可生成：

- [workspace/patched/buggy_code.py](/D:/ASTUDY2/works/TFD/ragService/workspace/patched/buggy_code.py)
- [workspace/tests/test_generated.py](/D:/ASTUDY2/works/TFD/ragService/workspace/tests/test_generated.py)
- [workspace/reports/final_report.md](/D:/ASTUDY2/works/TFD/ragService/workspace/reports/final_report.md)
- [workspace/logs/run-dev-check.jsonl](/D:/ASTUDY2/works/TFD/ragService/workspace/logs/run-dev-check.jsonl)

## 7. 当前验证情况

目前已验证：

- Python 源码语法通过
- 关键模块导入通过
- fallback 主流程可执行
- 样例代码可产出 `analysis_summary`
- 样例代码可产出 `bug_locations`
- 样例代码可产出 `security_findings`
- 测试节点可返回 mock 通过结果
- 最终报告可写入 `workspace/reports/final_report.md`
- 非法工具参数会被拒绝并记录日志

# 结合 copilot_prompt.md 的下一阶段工作

根据 [copilot_prompt.md](/D:/ASTUDY2/works/TFD/ragService/doc/copilot_prompt.md)，虽然主流程闭环已经具备雏形，但下一阶段仍有几项关键要求没有补齐，尤其是“可恢复、可观测、可演示”的强化部分。

## 第一阶段：实现 checkpoint 与 resume

这是文档中的明确要求，下一阶段应优先补齐：

- 每个成功节点后保存 state checkpoint
- 路径格式：
  `workspace/checkpoints/<trace_id>/<node_name>.json`
- 支持通过 `--resume <trace_id>` 从最近成功节点恢复

建议优先实现：

- [app/utils/checkpoints.py](/D:/ASTUDY2/works/TFD/ragService/app/utils/checkpoints.py)
- [app/main.py](/D:/ASTUDY2/works/TFD/ragService/app/main.py)

## 第二阶段：实现 CLI 入口

当前还缺真正的 CLI 入口。下一阶段应补：

- 参数解析
- `--input` 运行入口
- `--resume` 恢复入口
- `rich` 输出当前节点、状态、人工审核提示、最终报告路径

需要实现的文件：

- [app/main.py](/D:/ASTUDY2/works/TFD/ragService/app/main.py)

## 第三阶段：补 timeout 与 degraded mode

`copilot_prompt.md` 要求优先为以下节点增加超时控制：

- `propose_fix`
- `generate_tests`
- `run_tests`

超时后要求：

- 日志记录 `status = "timeout"`
- 写入 fallback 内容
- 工作流继续执行
- 在日志中标记 `degraded`

建议实现位置：

- [app/utils/timeout.py](/D:/ASTUDY2/works/TFD/ragService/app/utils/timeout.py)
- 对应节点文件

## 第四阶段：加强 Human-in-the-Loop

当前 `human_review` 仍是 mock 自动决策。下一阶段建议改为更贴近文档要求的 CLI 交互：

- 输入 `approve` 继续
- 输入 `reject` 返回 `propose_fix` 或结束流程
- reject 时允许附加意见供下一轮修复使用

对应文件：

- [app/nodes/human_review.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/human_review.py)
- [app/main.py](/D:/ASTUDY2/works/TFD/ragService/app/main.py)

## 第五阶段：补全文档

当前代码主干已经具备，下一阶段应开始整理交付文档：

- [README.md](/D:/ASTUDY2/works/TFD/ragService/README.md)
- [docs/architecture.md](/D:/ASTUDY2/works/TFD/ragService/docs/architecture.md)
- [docs/flowchart.md](/D:/ASTUDY2/works/TFD/ragService/docs/flowchart.md)

文档重点应包含：

- 项目简介
- 架构说明
- 环境准备
- 安装方式
- 运行方式
- Human-in-the-Loop 说明
- 工具防幻觉测试说明
- checkpoint 恢复说明
- 日志说明
- Mermaid 流程图

## 第六阶段：增强真实执行能力

如果后续想把项目从“演示版”推进到“更完整实现”，可以继续补：

- 真正的 pytest 执行而不总是 mock mode
- 更真实的 patch 应用逻辑
- 更完整的测试生成逻辑
- 更真实的 LLM 接入
- 更清晰的失败报告内容

这部分不是当前第一优先级，但会提升完整度。

# 推荐下一轮开发顺序

结合当前代码状态和 `copilot_prompt.md` 的要求，建议下一轮按下面顺序开发：

1. 先实现 `checkpoints.py`
2. 再实现 `main.py`
3. 然后给 `propose_fix`、`generate_tests`、`run_tests` 加 timeout 能力
4. 再把 `human_review` 改成更真实的 CLI 交互
5. 最后补 `README.md` 和 `docs/architecture.md`

# 建议下一会话的直接指令

如果下一会话继续开发，建议直接使用这句：

“请基于当前代码，优先实现 checkpoint/save-resume 和 CLI 入口，再补 `propose_fix`、`generate_tests`、`run_tests` 的 timeout/degraded mode，不必先追求真实 LLM 接入。”
