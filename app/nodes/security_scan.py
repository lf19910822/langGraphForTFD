from __future__ import annotations

import time

from app.logger import build_logger
from app.state import WorkflowState
from app.tools.security_scanner import security_scan as run_security_scan


def security_scan_node(state: WorkflowState) -> WorkflowState:
    trace_id = state["trace_id"]
    retry_count = state.get("retry_count", 0)
    logger = build_logger(trace_id)
    started = time.perf_counter()

    input_file = state["input_file"]
    result = run_security_scan(input_file, logger=logger)
    security_findings = result.data.get("security_findings", []) if result.ok else []
    status = "success" if result.ok else "error"

    logger.node_event(
        node="security_scan",
        status=status,
        duration_ms=int((time.perf_counter() - started) * 1000),
        input_summary=f"input_file={input_file}",
        output_summary=f"security_count={len(security_findings)}",
        retry_count=retry_count,
    )
    return {
        "security_findings": security_findings,
        "error_message": result.error,
    }
