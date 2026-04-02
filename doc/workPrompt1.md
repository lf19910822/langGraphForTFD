# 当前工作说明

本次工作已根据 [copilot_prompt.md](/D:/ASTUDY2/works/TFD/ragService/doc/copilot_prompt.md) 为项目生成第一版 Python 项目骨架。

已完成内容：

- 创建项目主目录骨架：`app/`、`docs/`、`samples/`、`workspace/`
- 创建 `app/` 下的子模块目录：`agents/`、`nodes/`、`tools/`、`utils/`
- 创建文档要求中的全部骨架文件，当前大多为空文件
- 生成基础依赖文件 `requirements.txt`
- 生成环境变量示例 `.env.example`
- 生成最小化说明文件 `README.md`
- 创建运行时子目录：`workspace/input/`、`workspace/patched/`、`workspace/tests/`、`workspace/reports/`、`workspace/logs/`、`workspace/checkpoints/`

当前状态：

- 项目结构已经齐全，适合继续逐步填充实现
- 目前还没有写入 LangGraph 工作流、节点逻辑、工具调用封装、日志、checkpoint、mock mode 等核心代码
- `doc/` 目录中的原始材料未被改动

# 下一步工作

根据 `copilot_prompt.md`，下一步建议严格按下面顺序继续开发：

1. 完善 [requirements.txt](/D:/ASTUDY2/works/TFD/ragService/requirements.txt)
2. 实现 [state.py](/D:/ASTUDY2/works/TFD/ragService/app/state.py)
3. 实现 [schemas.py](/D:/ASTUDY2/works/TFD/ragService/app/schemas.py)
4. 实现 [logger.py](/D:/ASTUDY2/works/TFD/ragService/app/logger.py)
5. 实现 `app/tools/` 下的工具层，并加入 Pydantic 输入校验与统一安全调用入口
6. 实现 `app/nodes/` 下的节点文件，保证每个节点只负责自己的状态字段
7. 实现 [graph.py](/D:/ASTUDY2/works/TFD/ragService/app/graph.py)，用 LangGraph 组织多 Agent 工作流
8. 实现 [main.py](/D:/ASTUDY2/works/TFD/ragService/app/main.py)，提供 CLI 入口和 `--resume` 能力
9. 扩写 [README.md](/D:/ASTUDY2/works/TFD/ragService/README.md)
10. 补全 [architecture.md](/D:/ASTUDY2/works/TFD/ragService/docs/architecture.md)

# 开发重点提醒

下一轮开发时应优先满足这些硬性要求：

- 使用 LangGraph，而不是线性脚本
- 实现 `analyze_code -> fan-out(locates_bug, security_scan) -> merge_findings` 的并行/汇聚结构
- 加入 `human_review` 节点
- 加入最大 3 次重试的条件分支
- 所有工具调用都要有 Pydantic Schema 校验
- 支持 mock mode，避免因没有真实 LLM 配置而无法演示
- 每个节点执行后输出结构化 JSON 日志
- 预留 checkpoint 恢复能力

# 建议的新会话起点

你下一个会话可以直接要求：

“请基于当前骨架，先实现 `state.py`、`schemas.py`、`logger.py`，再实现工具层的安全调用入口，不要一次性把所有业务写满。”

这样可以先把状态模型、Schema 校验、日志与工具防幻觉能力打稳，再继续接 LangGraph 主流程。
