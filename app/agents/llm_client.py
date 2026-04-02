from __future__ import annotations

from app.config import AppConfig


class LLMClient:
    def __init__(self, config: AppConfig) -> None:
        self.config = config

    @property
    def mock_mode(self) -> bool:
        return self.config.mock_mode

    def generate_fix_plan(self, findings_summary: str) -> str:
        if self.mock_mode:
            return (
                "Mock fix plan: guard risky operations, replace unsafe patterns, "
                "and make the sample code safe to execute."
            )
        return (
            f"LLM-backed fix plan placeholder for model {self.config.model_name}: "
            f"{findings_summary}"
        )
