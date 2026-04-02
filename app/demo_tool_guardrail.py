from __future__ import annotations

import json

from app.logger import build_logger
from app.tools.patch_applier import apply_patch
from app.tools.security_scanner import security_scan
from app.tools.test_runner import run_tests


def main() -> int:
    trace_id = "tool-guardrail-demo"
    logger = build_logger(trace_id)

    cases = [
        (
            "patch_applier_invalid_source",
            apply_patch(
                source_file="",
                patch_text="print('patched')",
                output_file="workspace/patched/guardrail_demo.py",
                logger=logger,
            ),
        ),
        (
            "security_scanner_invalid_path",
            security_scan(
                file_path="",
                logger=logger,
            ),
        ),
        (
            "test_runner_invalid_path",
            run_tests(
                test_file="workspace/tests",
                working_directory=".",
                mock_mode=False,
                logger=logger,
            ),
        ),
    ]

    print("=== Tool Guardrail Demo ===")
    print(f"trace_id: {trace_id}")
    print("Each case below should be rejected before the tool executes.")
    print()

    for case_name, result in cases:
        print(f"[CASE] {case_name}")
        print(json.dumps(result.model_dump(), indent=2, ensure_ascii=False, default=str))
        print()

    print("Log file:")
    print(f"workspace/logs/run-{trace_id}.jsonl")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
