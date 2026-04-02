from __future__ import annotations

from app.state import WorkflowState


class ReportAgent:
    def build_report(self, state: WorkflowState) -> str:
        bug_count = len(state.get("bug_locations", []))
        security_count = len(state.get("security_findings", []))
        test_results = state.get("test_results", {})
        passed = test_results.get("passed", False)

        return "\n".join(
            [
                "# Final Report",
                "",
                f"- Input file: {state.get('input_file', '')}",
                f"- Working file: {state.get('working_file', '')}",
                f"- Analysis summary: {state.get('analysis_summary', '')}",
                f"- Bug locations: {bug_count}",
                f"- Security findings: {security_count}",
                f"- Fix plan: {state.get('fix_plan', '')}",
                f"- Human decision: {state.get('human_decision', '')}",
                f"- Validation passed: {passed}",
                f"- Retry count: {state.get('retry_count', 0)}",
                "",
                "## Test Summary",
                "",
                test_results.get("summary", "No tests executed."),
                "",
                "## Conclusion",
                "",
                "Workflow completed." if passed else "Workflow ended without passing validation.",
            ]
        )
