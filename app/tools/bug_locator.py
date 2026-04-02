from __future__ import annotations

import ast
from pathlib import Path

from app.logger import JsonLogger
from app.schemas import BugLocateInput
from app.tools.base import safe_invoke_tool


def _run_bug_locator(payload: BugLocateInput) -> dict[str, object]:
    source = Path(payload.file_path).read_text(encoding="utf-8")
    tree = ast.parse(source)
    findings: list[dict[str, object]] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            findings.append(
                {
                    "line": getattr(node, "lineno", 0),
                    "type": "ZeroDivisionRisk",
                    "reason": "Division expression detected; denominator safety not verified.",
                }
            )
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "eval":
            findings.append(
                {
                    "line": getattr(node, "lineno", 0),
                    "type": "EvalUsage",
                    "reason": "Use of eval may indicate unsafe or brittle logic.",
                }
            )

    return {"bug_locations": findings}


def locate_bug(file_path: str, logger: JsonLogger | None = None):
    return safe_invoke_tool(
        "bug_locator",
        BugLocateInput,
        {"file_path": file_path},
        _run_bug_locator,
        logger=logger,
    )
