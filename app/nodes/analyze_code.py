from __future__ import annotations

import time
import uuid

from app.logger import build_logger
from app.state import WorkflowState
from app.tools.static_analyzer import analyze_code as run_static_analysis


def analyze_code_node(state: WorkflowState) -> WorkflowState:
    trace_id = state.get("trace_id", str(uuid.uuid4()))
    retry_count = state.get("retry_count", 0)
    logger = build_logger(trace_id)
    started = time.perf_counter()

    input_file = state["input_file"]
    result = run_static_analysis(input_file, logger=logger)
    summary = result.data.get("summary", "") if result.ok else ""
    status = "success" if result.ok else "error"

    logger.node_event(
        node="analyze_code",
        status=status,
        duration_ms=int((time.perf_counter() - started) * 1000),
        input_summary=f"input_file={input_file}",
        output_summary=summary or (result.error or "no summary"),
        retry_count=retry_count,
    )
    return {
        "trace_id": trace_id,
        "analysis_summary": summary,
        "status": "analyzed" if result.ok else "error",
        "error_message": result.error,
        "max_retries": state.get("max_retries", 3),
        "retry_count": retry_count,
    }
