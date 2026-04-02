from __future__ import annotations

from pathlib import Path

from app.logger import JsonLogger
from app.schemas import SecurityScanInput
from app.tools.base import safe_invoke_tool


def _run_security_scan(payload: SecurityScanInput) -> dict[str, object]:
    source = Path(payload.file_path).read_text(encoding="utf-8")
    findings: list[dict[str, object]] = []
    for line_no, line in enumerate(source.splitlines(), start=1):
        if "eval(" in line:
            findings.append(
                {
                    "line": line_no,
                    "severity": "high",
                    "issue": "eval_usage",
                    "reason": "Detected eval usage.",
                }
            )
        if "exec(" in line:
            findings.append(
                {
                    "line": line_no,
                    "severity": "high",
                    "issue": "exec_usage",
                    "reason": "Detected exec usage.",
                }
            )
    return {"security_findings": findings}


def security_scan(file_path: str, logger: JsonLogger | None = None):
    return safe_invoke_tool(
        "security_scanner",
        SecurityScanInput,
        {"file_path": file_path},
        _run_security_scan,
        logger=logger,
    )
