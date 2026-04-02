from __future__ import annotations

from pathlib import Path

from app.logger import JsonLogger
from app.schemas import TestGenerateInput
from app.tools.base import safe_invoke_tool


def _run_test_generator(payload: TestGenerateInput) -> dict[str, object]:
    output_path = Path(payload.output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    template = f'''def test_generated_placeholder():
    """
    Source: {payload.source_file}
    Bug summary: {payload.bug_summary or "n/a"}
    """
    assert True
'''
    output_path.write_text(template, encoding="utf-8")
    return {"generated_tests": template, "output_file": str(output_path)}


def generate_tests(
    source_file: str,
    output_file: str,
    bug_summary: str = "",
    logger: JsonLogger | None = None,
):
    return safe_invoke_tool(
        "test_generator",
        TestGenerateInput,
        {
            "source_file": source_file,
            "output_file": output_file,
            "bug_summary": bug_summary,
        },
        _run_test_generator,
        logger=logger,
    )
