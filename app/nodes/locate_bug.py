from __future__ import annotations

import time

from app.logger import build_logger
from app.state import WorkflowState
from app.tools.bug_locator import locate_bug as run_bug_locator


def locate_bug_node(state: WorkflowState) -> WorkflowState:
    trace_id = state["trace_id"]
    retry_count = state.get("retry_count", 0)
    logger = build_logger(trace_id)
    started = time.perf_counter()

    input_file = state["input_file"]
    result = run_bug_locator(input_file, logger=logger)
    bug_locations = result.data.get("bug_locations", []) if result.ok else []
    status = "success" if result.ok else "error"

    logger.node_event(
        node="locate_bug",
        status=status,
        duration_ms=int((time.perf_counter() - started) * 1000),
        input_summary=f"input_file={input_file}",
        output_summary=f"bug_count={len(bug_locations)}",
        retry_count=retry_count,
    )
    return {
        "bug_locations": bug_locations,
        "error_message": result.error,
    }
