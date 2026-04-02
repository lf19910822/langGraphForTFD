from __future__ import annotations

import time
from typing import Any, Callable

from pydantic import BaseModel, ValidationError

from app.logger import JsonLogger
from app.schemas import BaseToolResult


def safe_invoke_tool(
    tool_name: str,
    schema_model: type[BaseModel],
    payload: dict[str, Any],
    fn: Callable[[BaseModel], dict[str, Any]],
    logger: JsonLogger | None = None,
) -> BaseToolResult:
    started = time.perf_counter()
    try:
        validated = schema_model.model_validate(payload)
    except ValidationError as exc:
        if logger is not None:
            logger.tool_event(
                tool_name=tool_name,
                status="rejected",
                message="schema validation failed",
                payload={"errors": exc.errors(), "input": payload},
            )
        return BaseToolResult(
            ok=False,
            tool_name=tool_name,
            error="schema validation failed",
            data={"errors": exc.errors()},
        )

    try:
        result = fn(validated)
        duration_ms = int((time.perf_counter() - started) * 1000)
        if logger is not None:
            logger.tool_event(
                tool_name=tool_name,
                status="success",
                message=f"completed in {duration_ms}ms",
                payload={"input": validated.model_dump()},
            )
        return BaseToolResult(ok=True, tool_name=tool_name, data=result)
    except Exception as exc:  # pragma: no cover - defensive wrapper
        if logger is not None:
            logger.tool_event(
                tool_name=tool_name,
                status="error",
                message=str(exc),
                payload={"input": validated.model_dump()},
            )
        return BaseToolResult(ok=False, tool_name=tool_name, error=str(exc))
