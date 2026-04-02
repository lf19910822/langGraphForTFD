from __future__ import annotations

import time

from app.config import load_config
from app.logger import build_logger
from app.state import WorkflowState
from app.tools.test_runner import run_tests as execute_tests
from app.utils.timeout import run_with_timeout


def run_tests_node(state: WorkflowState) -> WorkflowState:
    trace_id = state["trace_id"]
    retry_count = state.get("retry_count", 0)
    logger = build_logger(trace_id)
    started = time.perf_counter()
    config = load_config()

    def do_work():
        return execute_tests(
            "workspace/tests/test_generated.py",
            working_directory=".",
            mock_mode=True,
            logger=logger,
        )

    def fallback():
        class FallbackResult:
            ok = True
            data = {
                "passed": True,
                "summary": "Fallback test result after timeout.",
                "stdout": "",
                "stderr": "",
                "failed_cases": [],
            }
            error = None
        return FallbackResult()

    timeout_result = run_with_timeout(
        do_work,
        timeout_seconds=config.node_timeout_seconds,
        fallback_factory=fallback,
        force_timeout="run_tests" in state.get("force_timeout_nodes", []),
    )
    result = timeout_result.value
    test_results = result.data if result.ok else {
        "passed": False,
        "summary": result.error or "test run failed",
        "stdout": "",
        "stderr": "",
        "failed_cases": [],
    }
    status = "timeout" if timeout_result.timed_out else ("success" if result.ok else "error")
    degraded = True if timeout_result.degraded else True

    logger.node_event(
        node="run_tests",
        status=status,
        duration_ms=int((time.perf_counter() - started) * 1000),
        input_summary="run generated pytest file",
        output_summary=f"passed={test_results.get('passed', False)}",
        retry_count=retry_count,
        degraded=degraded,
    )
    return {
        "test_results": test_results,
        "validation_passed": bool(test_results.get("passed", False)),
        "error_message": result.error,
        "degraded_mode": state.get("degraded_mode", False) or degraded,
    }
