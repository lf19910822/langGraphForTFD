from __future__ import annotations

import time
from pathlib import Path

from app.agents.report_agent import ReportAgent
from app.logger import build_logger
from app.state import WorkflowState


def generate_report_node(state: WorkflowState) -> WorkflowState:
    trace_id = state["trace_id"]
    retry_count = state.get("retry_count", 0)
    logger = build_logger(trace_id)
    started = time.perf_counter()

    report = ReportAgent().build_report(state)
    report_path = Path("workspace/reports/final_report.md")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report, encoding="utf-8")

    logger.node_event(
        node="generate_report",
        status="success",
        duration_ms=int((time.perf_counter() - started) * 1000),
        input_summary="assemble final workflow report",
        output_summary=f"report_path={report_path}",
        retry_count=retry_count,
    )
    return {
        "final_report": report,
        "status": "completed",
    }
