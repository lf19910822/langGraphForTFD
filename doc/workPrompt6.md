# 当前已有工作内容

本阶段已经在项目骨架、基础层、节点层、完整闭环流程、checkpoint/save-resume、CLI 入口的基础上，继续补充了 `timeout/degraded mode` 和更贴近 CLI 的 `human_review` 交互能力。当前项目已经具备一条可演示的 mock-friendly 多 Agent 工作流主线。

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
- 节点超时秒数配置读取能力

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
- `propose_fix`、`generate_tests`、`run_tests` 已支持 timeout/degraded mode
- `human_review` 已支持 mock 决策和可选 CLI 交互

## 5. 已完成的 timeout 与 degraded mode

已实现：

- [app/utils/timeout.py](/D:/ASTUDY2/works/TFD/ragService/app/utils/timeout.py)

已接入的节点：

- [app/nodes/propose_fix.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/propose_fix.py)
- [app/nodes/generate_tests.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/generate_tests.py)
- [app/nodes/run_tests.py](/D:/ASTUDY2/works/TFD/ragService/app/nodes/run_tests.py)

当前 timeout 行为包括：

- 节点执行超时后返回 fallback 内容
- 工作流继续执行，不整体中断
- 结构化日志记录 `status = "timeout"`
- 日志和状态中标记 `degraded`
- 可通过 CLI 参数强制演示 timeout 路径

## 6. 已完成的工作流与图编排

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

## 7. 已完成的 checkpoint 与 CLI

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
- `--comment`
- `--interactive-review`
- `--trace-id`
- `--force-timeout-node`

CLI 当前支持：

- 在有 `rich` 时使用更好的终端展示
- 在没有 `rich` 时自动降级为普通输出
- 通过参数演示 timeout/degraded path
- 通过参数控制 human review

## 8. 已完成的样例与输出产物

当前样例文件：

- [samples/buggy_code.py](/D:/ASTUDY2/works/TFD/ragService/samples/buggy_code.py)
- [samples/expected_behavior.md](/D:/ASTUDY2/works/TFD/ragService/samples/expected_behavior.md)

当前已验证可生成的产物：

- [workspace/patched/buggy_code.py](/D:/ASTUDY2/works/TFD/ragService/workspace/patched/buggy_code.py)
- [workspace/tests/test_generated.py](/D:/ASTUDY2/works/TFD/ragService/workspace/tests/test_generated.py)
- [workspace/reports/final_report.md](/D:/ASTUDY2/works/TFD/ragService/workspace/reports/final_report.md)
- [workspace/checkpoints/test-trace/generate_report.json](/D:/ASTUDY2/works/TFD/ragService/workspace/checkpoints/test-trace/generate_report.json)
- [workspace/checkpoints/forced-timeout/generate_report.json](/D:/ASTUDY2/works/TFD/ragService/workspace/checkpoints/forced-timeout/generate_report.json)
- [workspace/logs/run-forced-timeout.jsonl](/D:/ASTUDY2/works/TFD/ragService/workspace/logs/run-forced-timeout.jsonl)

## 9. 当前验证情况

目前已经验证：

- Python 源码语法通过
- 关键模块导入通过
- fallback 主流程可执行
- `python -m app.main --input ...` 可执行
- `python -m app.main --resume ...` 可执行
- checkpoint 文件可按节点落盘
- timeout/degraded path 可通过 `--force-timeout-node` 演示
- 最终报告可写入工作区
- 非法工具参数可被拒绝并记录日志

# 结合 copilot_prompt.md 的下一阶段工作

根据 [copilot_prompt.md](/D:/ASTUDY2/works/TFD/ragService/doc/copilot_prompt.md)，当前项目已经覆盖主流程、checkpoint、resume、timeout、degraded mode 和基础人机交互。下一阶段最应优先补齐的是正式交付文档和架构说明。

## 第一阶段：补全 README.md

这是下一阶段最值得优先处理的部分。`copilot_prompt.md` 明确要求 `README.md` 至少包含：

- 项目简介
- 架构说明
- 环境准备
- 安装方式
- 运行方式
- Human-in-the-Loop 演示说明
- 工具防幻觉测试说明
- Checkpoint 恢复说明
- 日志说明
- 项目流程图

建议重点说明：

- 当前项目以 mock-friendly 演示为主
- 本地不安装依赖也可以先阅读和展示代码结构
- 如果要真实运行，推荐 Python 3.11+ 和 requirements 中依赖

## 第二阶段：补全 docs/architecture.md

`copilot_prompt.md` 要求该文档至少说明：

- 需求概览
- 节点说明
- 状态字段说明
- 工具层 Schema 防幻觉设计
- 条件分支与重试逻辑
- fan-out / fan-in 说明
- Human-in-the-Loop 说明
- 可观测性设计
- 加分项说明
- Mermaid 流程图

这份文档应成为老师或面试官快速理解项目结构的核心材料。

## 第三阶段：补全 docs/flowchart.md

建议单独把流程图和关键路径放在：

- [docs/flowchart.md](/D:/ASTUDY2/works/TFD/ragService/docs/flowchart.md)

应包含：

- Mermaid 主流程图
- fan-out / fan-in 结构说明
- human review 分支说明
- 重试与终止条件说明

## 第四阶段：整理演示说明

当前代码已经支持以下几种演示路径，下一阶段应在文档中明确写出来：

- 正常 mock 流程演示
- `reject` 人工审核演示
- `--resume <trace_id>` 恢复演示
- `--force-timeout-node` 触发 timeout/degraded 演示
- 非法工具参数拒绝执行演示

这些内容非常符合 `copilot_prompt.md` 中“可展示给老师/面试官”的要求。

## 第五阶段：如有余力再增强真实执行能力

如果后续还想继续提升完整度，可以再考虑：

- 真正接入 `langgraph` 并验证分支执行
- 真实 pytest 执行替代 mock
- 更真实的 patch 应用逻辑
- 更真实的测试生成逻辑
- 更真实的 LLM 接入
- 更清晰的失败报告

这部分不是下一轮第一优先级。

# 推荐下一轮开发顺序

建议下一轮按这个顺序推进：

1. 先完善 [README.md](/D:/ASTUDY2/works/TFD/ragService/README.md)
2. 再完善 [docs/architecture.md](/D:/ASTUDY2/works/TFD/ragService/docs/architecture.md)
3. 再完善 [docs/flowchart.md](/D:/ASTUDY2/works/TFD/ragService/docs/flowchart.md)
4. 最后补一份更聚焦演示步骤的说明

# 建议下一会话的直接指令

如果下一会话继续开发，建议直接使用这句：

“请基于当前代码，优先补全 README.md、docs/architecture.md、docs/flowchart.md，把主流程、checkpoint、timeout/degraded mode、human review 和演示方法整理成正式交付文档。”
