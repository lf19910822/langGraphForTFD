from __future__ import annotations

import ast
from pathlib import Path

from app.logger import JsonLogger
from app.schemas import StaticAnalyzeInput
from app.tools.base import safe_invoke_tool


def _run_static_analyzer(payload: StaticAnalyzeInput) -> dict[str, object]:
    source = Path(payload.file_path).read_text(encoding="utf-8")
    tree = ast.parse(source)
    function_count = sum(isinstance(node, ast.FunctionDef) for node in ast.walk(tree))
    class_count = sum(isinstance(node, ast.ClassDef) for node in ast.walk(tree))
    lines = len(source.splitlines())
    summary = (
        f"Parsed {lines} lines, {function_count} functions, {class_count} classes. "
        "Static analyzer placeholder completed."
    )
    return {"summary": summary}


def analyze_code(file_path: str, logger: JsonLogger | None = None):
    return safe_invoke_tool(
        "static_analyzer",
        StaticAnalyzeInput,
        {"file_path": file_path},
        _run_static_analyzer,
        logger=logger,
    )
