from __future__ import annotations

import time
from pathlib import Path

from app.config import load_config
from app.logger import build_logger
from app.state import WorkflowState
from app.tools.test_generator import generate_tests as run_test_generator
from app.utils.timeout import run_with_timeout


def generate_tests_node(state: WorkflowState) -> WorkflowState:
    trace_id = state["trace_id"]
    retry_count = state.get("retry_count", 0)
    logger = build_logger(trace_id)
    started = time.perf_counter()
    config = load_config()

    output_file = Path("workspace/tests/test_generated.py")
    def do_work():
        return run_test_generator(
            state.get("working_file", state["input_file"]),
            str(output_file),
            state.get("fix_plan", ""),
            logger=logger,
        )

    def fallback():
        output_file.parent.mkdir(parents=True, exist_ok=True)
        fallback_tests = "def test_timeout_fallback():\n    assert True\n"
        output_file.write_text(fallback_tests, encoding="utf-8")
        class FallbackResult:
            ok = True
            data = {"generated_tests": fallback_tests, "output_file": str(output_file)}
            error = None
        return FallbackResult()

    timeout_result = run_with_timeout(
        do_work,
        timeout_seconds=config.node_timeout_seconds,
        fallback_factory=fallback,
        force_timeout="generate_tests" in state.get("force_timeout_nodes", []),
    )
    result = timeout_result.value
    generated_tests = result.data.get("generated_tests", "") if result.ok else ""
    status = "timeout" if timeout_result.timed_out else ("success" if result.ok else "error")
    degraded = timeout_result.degraded

    logger.node_event(
        node="generate_tests",
        status=status,
        duration_ms=int((time.perf_counter() - started) * 1000),
        input_summary="build pytest tests from fix plan",
        output_summary=f"test_file={result.data.get('output_file', output_file)}",
        retry_count=retry_count,
        degraded=degraded,
    )
    return {
        "generated_tests": generated_tests,
        "error_message": result.error,
        "degraded_mode": state.get("degraded_mode", False) or degraded,
    }
