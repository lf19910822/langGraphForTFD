from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from app.logger import JsonLogger
from app.schemas import TestRunInput
from app.tools.base import safe_invoke_tool


def _run_test_runner(payload: TestRunInput) -> dict[str, object]:
    if payload.mock_mode:
        return {
            "passed": True,
            "summary": "Mock mode test run passed.",
            "stdout": "",
            "stderr": "",
            "failed_cases": [],
        }

    test_path = Path(payload.test_file)
    cwd = payload.working_directory or str(test_path.parent)
    completed = subprocess.run(
        [sys.executable, "-m", "pytest", str(test_path)],
        capture_output=True,
        text=True,
        cwd=cwd,
        check=False,
    )
    passed = completed.returncode == 0
    return {
        "passed": passed,
        "summary": "pytest passed" if passed else "pytest failed",
        "stdout": completed.stdout,
        "stderr": completed.stderr,
        "failed_cases": [] if passed else [test_path.name],
    }


def run_tests(
    test_file: str,
    working_directory: str | None = None,
    mock_mode: bool = False,
    logger: JsonLogger | None = None,
):
    return safe_invoke_tool(
        "test_runner",
        TestRunInput,
        {
            "test_file": test_file,
            "working_directory": working_directory,
            "mock_mode": mock_mode,
        },
        _run_test_runner,
        logger=logger,
    )
