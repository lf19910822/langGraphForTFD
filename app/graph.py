from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from time import perf_counter
from typing import Callable, Literal

from app.logger import build_logger
from app.nodes.apply_fix import apply_fix_node
from app.nodes.analyze_code import analyze_code_node
from app.nodes.decide_next_step import decide_next_step_node, route_after_test_decision
from app.nodes.generate_report import generate_report_node
from app.nodes.generate_tests import generate_tests_node
from app.nodes.human_review import human_review_node
from app.nodes.locate_bug import locate_bug_node
from app.nodes.merge_findings import merge_findings_node
from app.nodes.propose_fix import propose_fix_node
from app.nodes.run_tests import run_tests_node
from app.nodes.security_scan import security_scan_node
from app.state import WorkflowState
from app.utils.checkpoints import save_checkpoint

try:
    from langgraph.graph import END, START, StateGraph

    HAS_LANGGRAPH = True
except ModuleNotFoundError:
    END = "__end__"
    START = "__start__"
    StateGraph = None
    HAS_LANGGRAPH = False


def route_after_human_review(state: WorkflowState) -> Literal["approved", "rejected"]:
    return "approved" if state.get("human_decision") == "approve" else "rejected"


NODE_ORDER = [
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
]


def _run_and_checkpoint(
    current: WorkflowState,
    node_name: str,
    fn: Callable[[WorkflowState], WorkflowState],
    save_checkpoints: bool,
) -> WorkflowState:
    current.update(fn(current))
    if save_checkpoints and current.get("trace_id"):
        checkpoint_path = save_checkpoint(current["trace_id"], node_name, current)
        current["checkpoint_path"] = checkpoint_path
    return current


def _run_parallel_bug_scan(
    current: WorkflowState,
    *,
    save_checkpoints: bool,
) -> WorkflowState:
    trace_id = current["trace_id"]
    logger = build_logger(trace_id)
    barrier = Barrier(2)
    retry_count = current.get("retry_count", 0)

    def wrap(node_name: str, fn: Callable[[WorkflowState], WorkflowState]):
        def runner():
            started = perf_counter()
            barrier.wait()
            result = fn(current)
            ended = perf_counter()
            return node_name, result, started, ended

        return runner

    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [
            executor.submit(wrap("locate_bug", locate_bug_node)),
            executor.submit(wrap("security_scan", security_scan_node)),
        ]
        results = [future.result() for future in futures]

    evidence_nodes: list[dict[str, float | str]] = []
    intervals: list[tuple[float, float]] = []

    for node_name, result, started, ended in results:
        current.update(result)
        intervals.append((started, ended))
        evidence_nodes.append(
            {
                "node": node_name,
                "started_ms": round(started * 1000, 3),
                "ended_ms": round(ended * 1000, 3),
                "duration_ms": round((ended - started) * 1000, 3),
            }
        )
        if save_checkpoints:
            checkpoint_path = save_checkpoint(trace_id, node_name, current)
            current["checkpoint_path"] = checkpoint_path

    latest_start = max(interval[0] for interval in intervals)
    earliest_end = min(interval[1] for interval in intervals)
    overlap_ms = max(0.0, (earliest_end - latest_start) * 1000)
    parallel_evidence = {
        "block": "bug_scan_parallel",
        "nodes": evidence_nodes,
        "overlap_ms": round(overlap_ms, 3),
        "retry_count": retry_count,
    }
    current["parallel_evidence"] = parallel_evidence
    logger.parallel_event(
        block="bug_scan_parallel",
        nodes=evidence_nodes,
        overlap_ms=round(overlap_ms, 3),
    )
    return current


class SimpleCompiledGraph:
    def invoke(
        self,
        state: WorkflowState,
        *,
        start_node: str | None = None,
        save_checkpoints: bool = False,
    ) -> WorkflowState:
        current = dict(state)
        current.setdefault("max_retries", 3)

        if start_node in (None, "analyze_code"):
            current = _run_and_checkpoint(current, "analyze_code", analyze_code_node, save_checkpoints)
            current = _run_parallel_bug_scan(current, save_checkpoints=save_checkpoints)
            current = _run_and_checkpoint(current, "merge_findings", merge_findings_node, save_checkpoints)

        max_cycles = current.get("max_retries", 3) + 1
        cycles = 0
        while cycles < max_cycles:
            cycles += 1
            if start_node in (None, "propose_fix", "human_review", "apply_fix", "generate_tests", "run_tests", "decide_next_step", "generate_report"):
                current = _run_and_checkpoint(current, "propose_fix", propose_fix_node, save_checkpoints)
            if start_node in (None, "human_review", "apply_fix", "generate_tests", "run_tests", "decide_next_step", "generate_report"):
                current = _run_and_checkpoint(current, "human_review", human_review_node, save_checkpoints)
            if route_after_human_review(current) == "rejected":
                start_node = "propose_fix"
                continue

            if start_node in (None, "apply_fix", "generate_tests", "run_tests", "decide_next_step", "generate_report"):
                current = _run_and_checkpoint(current, "apply_fix", apply_fix_node, save_checkpoints)
            if start_node in (None, "generate_tests", "run_tests", "decide_next_step", "generate_report"):
                current = _run_and_checkpoint(current, "generate_tests", generate_tests_node, save_checkpoints)
            if start_node in (None, "run_tests", "decide_next_step", "generate_report"):
                current = _run_and_checkpoint(current, "run_tests", run_tests_node, save_checkpoints)
            if start_node in (None, "decide_next_step", "generate_report"):
                current = _run_and_checkpoint(current, "decide_next_step", decide_next_step_node, save_checkpoints)
            if route_after_test_decision(current) == "propose_fix":
                start_node = "propose_fix"
                continue

            if start_node in (None, "generate_report"):
                current = _run_and_checkpoint(current, "generate_report", generate_report_node, save_checkpoints)
            break

        if not current.get("final_report"):
            current = _run_and_checkpoint(current, "generate_report", generate_report_node, save_checkpoints)
        return current


def build_graph():
    if not HAS_LANGGRAPH:
        return SimpleCompiledGraph()

    graph = StateGraph(WorkflowState)

    graph.add_node("analyze_code", analyze_code_node)
    graph.add_node("locate_bug", locate_bug_node)
    graph.add_node("security_scan", security_scan_node)
    graph.add_node("merge_findings", merge_findings_node)
    graph.add_node("propose_fix", propose_fix_node)
    graph.add_node("human_review", human_review_node)
    graph.add_node("apply_fix", apply_fix_node)
    graph.add_node("generate_tests", generate_tests_node)
    graph.add_node("run_tests", run_tests_node)
    graph.add_node("decide_next_step", decide_next_step_node)
    graph.add_node("generate_report", generate_report_node)

    graph.add_edge(START, "analyze_code")
    graph.add_edge("analyze_code", "locate_bug")
    graph.add_edge("analyze_code", "security_scan")
    graph.add_edge("locate_bug", "merge_findings")
    graph.add_edge("security_scan", "merge_findings")
    graph.add_edge("merge_findings", "propose_fix")
    graph.add_edge("propose_fix", "human_review")
    graph.add_conditional_edges(
        "human_review",
        route_after_human_review,
        {
            "approved": "apply_fix",
            "rejected": "propose_fix",
        },
    )
    graph.add_edge("apply_fix", "generate_tests")
    graph.add_edge("generate_tests", "run_tests")
    graph.add_edge("run_tests", "decide_next_step")
    graph.add_conditional_edges(
        "decide_next_step",
        route_after_test_decision,
        {
            "generate_report": "generate_report",
            "propose_fix": "propose_fix",
        },
    )
    graph.add_edge("generate_report", END)

    return graph.compile()


def execute_workflow(
    state: WorkflowState,
    *,
    start_node: str | None = None,
    save_checkpoints: bool = False,
) -> WorkflowState:
    runner = SimpleCompiledGraph()
    return runner.invoke(state, start_node=start_node, save_checkpoints=save_checkpoints)
