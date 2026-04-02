from __future__ import annotations

import time

from app.agents.llm_client import LLMClient
from app.agents.repair_agent import RepairAgent
from app.config import load_config
from app.logger import build_logger
from app.state import WorkflowState
from app.utils.timeout import run_with_timeout


def propose_fix_node(state: WorkflowState) -> WorkflowState:
    trace_id = state["trace_id"]
    retry_count = state.get("retry_count", 0)
    logger = build_logger(trace_id)
    started = time.perf_counter()

    config = load_config()
    agent = RepairAgent(LLMClient(config))

    def do_work() -> tuple[str, str]:
        return agent.propose_fix(state.get("merged_findings", {}))

    def fallback() -> tuple[str, str]:
        return (
            "Fallback fix plan: continue with a minimal safe patch because proposal generation timed out.",
            "# Fallback patch placeholder\n# Timeout triggered degraded repair mode.\n",
        )

    timeout_result = run_with_timeout(
        do_work,
        timeout_seconds=config.node_timeout_seconds,
        fallback_factory=fallback,
        force_timeout="propose_fix" in state.get("force_timeout_nodes", []),
    )
    fix_plan, patch_text = timeout_result.value
    status = "timeout" if timeout_result.timed_out else "success"
    degraded = timeout_result.degraded or config.mock_mode

    logger.node_event(
        node="propose_fix",
        status=status,
        duration_ms=int((time.perf_counter() - started) * 1000),
        input_summary="merged findings ready for repair proposal",
        output_summary=f"generated patch outline with {len(patch_text.splitlines())} lines",
        retry_count=retry_count,
        degraded=degraded,
    )
    return {
        "fix_plan": fix_plan,
        "patch_text": patch_text,
        "degraded_mode": degraded,
    }
