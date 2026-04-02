from __future__ import annotations

import argparse
import uuid
from pathlib import Path

from app.graph import execute_workflow
from app.utils.checkpoints import latest_state, next_node_after

try:
    from rich.console import Console
    from rich.panel import Panel
except ModuleNotFoundError:
    class Console:  # type: ignore[override]
        def print(self, message: str) -> None:
            print(message)

    class Panel:
        @staticmethod
        def fit(message: str, title: str = "") -> str:
            return f"[{title}] {message}" if title else message


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Multi-agent code reviewer CLI")
    parser.add_argument("--input", dest="input_file", help="Path to input python file")
    parser.add_argument("--resume", dest="resume_trace_id", help="Resume from latest checkpoint trace id")
    parser.add_argument(
        "--decision",
        dest="human_decision",
        choices=["approve", "reject"],
        default=None,
        help="Mock human review decision",
    )
    parser.add_argument("--comment", dest="human_review_comment", default="", help="Optional human review comment")
    parser.add_argument(
        "--interactive-review",
        dest="interactive_review",
        action="store_true",
        help="Prompt for approve/reject during human review",
    )
    parser.add_argument(
        "--force-timeout-node",
        dest="force_timeout_nodes",
        action="append",
        choices=["propose_fix", "generate_tests", "run_tests"],
        help="Force a timeout fallback for a node, for demo purposes",
    )
    parser.add_argument("--trace-id", dest="trace_id", help="Optional trace id override")
    return parser


def run_from_input(
    input_file: str,
    human_decision: str | None,
    trace_id: str | None = None,
    human_review_comment: str = "",
    interactive_review: bool = False,
    force_timeout_nodes: list[str] | None = None,
) -> dict:
    file_path = Path(input_file)
    if not file_path.exists():
        raise FileNotFoundError(f"input file does not exist: {input_file}")

    initial_state = {
        "trace_id": trace_id or str(uuid.uuid4()),
        "input_file": str(file_path),
        "human_decision": human_decision or "approve",
        "human_review_comment": human_review_comment,
        "interactive_review": interactive_review,
        "force_timeout_nodes": force_timeout_nodes or [],
        "retry_count": 0,
        "max_retries": 3,
    }
    return execute_workflow(initial_state, save_checkpoints=True)


def run_from_resume(
    trace_id: str,
    human_decision: str | None,
    human_review_comment: str = "",
    interactive_review: bool = False,
    force_timeout_nodes: list[str] | None = None,
) -> dict:
    state = latest_state(trace_id)
    if state is None:
        raise FileNotFoundError(f"no checkpoints found for trace id: {trace_id}")

    state["human_decision"] = human_decision or state.get("human_decision", "approve")
    state["human_review_comment"] = human_review_comment
    state["interactive_review"] = interactive_review
    state["force_timeout_nodes"] = force_timeout_nodes or []
    start_node = next_node_after(state.get("last_completed_node", ""), [
        "analyze_code",
        "locate_bug",
        "security_scan",
        "merge_findings",
        "propose_fix",
        "human_review",
        "apply_fix",
        "generate_tests",
        "run_tests",
        "decide_next_step",
        "generate_report",
    ])

    if start_node is None:
        return state
    return execute_workflow(state, start_node=start_node, save_checkpoints=True)


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    console = Console()

    if not args.input_file and not args.resume_trace_id:
        parser.error("one of --input or --resume is required")

    try:
        if args.resume_trace_id:
            console.print(Panel.fit(f"Resuming trace: {args.resume_trace_id}", title="Workflow"))
            result = run_from_resume(
                args.resume_trace_id,
                args.human_decision,
                args.human_review_comment,
                args.interactive_review,
                args.force_timeout_nodes,
            )
        else:
            console.print(Panel.fit(f"Running input: {args.input_file}", title="Workflow"))
            result = run_from_input(
                args.input_file,
                args.human_decision,
                args.trace_id,
                args.human_review_comment,
                args.interactive_review,
                args.force_timeout_nodes,
            )
    except Exception as exc:
        console.print(f"[red]Error:[/red] {exc}")
        return 1

    console.print(f"Trace ID: {result.get('trace_id', '')}")
    console.print(f"Status: {result.get('status', '')}")
    console.print(f"Report: workspace/reports/final_report.md")
    checkpoint_path = result.get("checkpoint_path", "")
    if checkpoint_path:
        console.print(f"Last checkpoint: {checkpoint_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
