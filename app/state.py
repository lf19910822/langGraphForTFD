from __future__ import annotations

from typing import Any, TypedDict


class BugLocation(TypedDict, total=False):
    line: int
    type: str
    reason: str


class SecurityFinding(TypedDict, total=False):
    line: int
    severity: str
    issue: str
    reason: str


class TestResults(TypedDict, total=False):
    passed: bool
    summary: str
    stdout: str
    stderr: str
    failed_cases: list[str]


class NodeLog(TypedDict, total=False):
    trace_id: str
    node: str
    status: str
    duration_ms: int
    input_summary: str
    output_summary: str
    retry_count: int
    timestamp: str
    degraded: bool


class WorkflowState(TypedDict, total=False):
    trace_id: str
    input_file: str
    working_file: str
    original_code: str
    current_code: str
    analysis_summary: str
    bug_locations: list[BugLocation]
    security_findings: list[SecurityFinding]
    merged_findings: dict[str, Any]
    fix_plan: str
    patch_text: str
    human_decision: str
    human_review_comment: str
    generated_tests: str
    test_results: TestResults
    validation_passed: bool
    degraded_mode: bool
    interactive_review: bool
    force_timeout_nodes: list[str]
    parallel_evidence: dict[str, Any]
    retry_count: int
    max_retries: int
    node_logs: list[NodeLog]
    status: str
    error_message: str | None
    checkpoint_path: str | None
    final_report: str
