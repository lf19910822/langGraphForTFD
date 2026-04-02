from __future__ import annotations

from typing import Literal

from app.state import WorkflowState


def decide_next_step_node(state: WorkflowState) -> WorkflowState:
    retry_count = state.get("retry_count", 0)
    validation_passed = state.get("validation_passed", False)
    max_retries = state.get("max_retries", 3)

    if validation_passed:
        next_step: Literal["generate_report", "propose_fix"] = "generate_report"
        next_retry_count = retry_count
    elif retry_count < max_retries:
        next_step = "propose_fix"
        next_retry_count = retry_count + 1
    else:
        next_step = "generate_report"
        next_retry_count = retry_count

    return {
        "retry_count": next_retry_count,
        "status": next_step,
    }


def route_after_test_decision(state: WorkflowState) -> Literal["generate_report", "propose_fix"]:
    return "propose_fix" if state.get("status") == "propose_fix" else "generate_report"
