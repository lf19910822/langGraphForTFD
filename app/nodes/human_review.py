from __future__ import annotations

import sys
import time

from app.logger import build_logger
from app.state import WorkflowState


def human_review_node(state: WorkflowState) -> WorkflowState:
    trace_id = state["trace_id"]
    retry_count = state.get("retry_count", 0)
    logger = build_logger(trace_id)
    started = time.perf_counter()

    decision = state.get("human_decision", "").strip().lower()
    comment = state.get("human_review_comment", "").strip()

    if state.get("interactive_review") and sys.stdin.isatty():
        prompt = "Review fix plan. Enter approve/reject"
        if comment:
            prompt += f" [{comment}]"
        prompt += ": "
        decision = input(prompt).strip().lower() or decision or "approve"

    if decision not in {"approve", "reject"}:
        decision = "approve"

    logger.node_event(
        node="human_review",
        status="success",
        duration_ms=int((time.perf_counter() - started) * 1000),
        input_summary="cli or mock human review on proposed fix",
        output_summary=f"decision={decision}",
        retry_count=retry_count,
        degraded=not state.get("interactive_review", False),
    )
    return {"human_decision": decision, "human_review_comment": comment}
