from __future__ import annotations

from app.agents.llm_client import LLMClient


class RepairAgent:
    def __init__(self, llm_client: LLMClient) -> None:
        self.llm_client = llm_client

    def propose_fix(self, merged_findings: dict) -> tuple[str, str]:
        findings_summary = (
            f"analysis={bool(merged_findings.get('analysis_summary'))}, "
            f"bugs={len(merged_findings.get('bug_locations', []))}, "
            f"security={len(merged_findings.get('security_findings', []))}"
        )
        plan = self.llm_client.generate_fix_plan(findings_summary)
        patch_text = (
            "# Proposed patch placeholder\n"
            "# 1. Add input validation\n"
            "# 2. Avoid eval\n"
            "# 3. Add safe guards around risky operations\n"
        )
        return plan, patch_text
