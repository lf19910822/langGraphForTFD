from __future__ import annotations

import time

from app.logger import build_logger
from app.state import WorkflowState


def merge_findings_node(state: WorkflowState) -> WorkflowState:
    trace_id = state["trace_id"]
    retry_count = state.get("retry_count", 0)
    logger = build_logger(trace_id)
    started = time.perf_counter()

    merged_findings = {
        "analysis_summary": state.get("analysis_summary", ""),
        "bug_locations": state.get("bug_locations", []),
        "security_findings": state.get("security_findings", []),
    }

    logger.node_event(
        node="merge_findings",
        status="success",
        duration_ms=int((time.perf_counter() - started) * 1000),
        input_summary="combine analysis, bug findings, and security findings",
        output_summary=(
            f"bugs={len(merged_findings['bug_locations'])}, "
            f"security={len(merged_findings['security_findings'])}"
        ),
        retry_count=retry_count,
    )
    return {"merged_findings": merged_findings}
