from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class AppConfig:
    openai_api_key: str
    openai_base_url: str
    model_name: str
    mock_mode: bool
    max_retries: int = 3
    node_timeout_seconds: int = 30


def load_config() -> AppConfig:
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    base_url = os.getenv("OPENAI_BASE_URL", "").strip()
    model_name = os.getenv("MODEL_NAME", "gpt-4o-mini").strip() or "gpt-4o-mini"
    mock_mode = os.getenv("MOCK_MODE", "").strip().lower() in {"1", "true", "yes", "on"}
    timeout_seconds = int(os.getenv("NODE_TIMEOUT_SECONDS", "30").strip() or "30")
    if not api_key:
        mock_mode = True

    return AppConfig(
        openai_api_key=api_key,
        openai_base_url=base_url,
        model_name=model_name,
        mock_mode=mock_mode,
        node_timeout_seconds=timeout_seconds,
    )
