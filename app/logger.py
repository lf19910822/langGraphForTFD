from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class JsonLogger:
    def __init__(self, trace_id: str, log_dir: str = "workspace/logs") -> None:
        self.trace_id = trace_id
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.log_file = self.log_dir / f"run-{trace_id}.jsonl"

    def emit(self, payload: dict[str, Any]) -> dict[str, Any]:
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            **payload,
        }
        with self.log_file.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event, ensure_ascii=True, default=str) + "\n")
        return event

    def node_event(
        self,
        *,
        node: str,
        status: str,
        duration_ms: int,
        input_summary: str,
        output_summary: str,
        retry_count: int,
        degraded: bool = False,
    ) -> dict[str, Any]:
        return self.emit(
            {
                "trace_id": self.trace_id,
                "node": node,
                "status": status,
                "duration_ms": duration_ms,
                "input_summary": input_summary,
                "output_summary": output_summary,
                "retry_count": retry_count,
                "degraded": degraded,
            }
        )

    def tool_event(
        self,
        *,
        tool_name: str,
        status: str,
        message: str,
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        return self.emit(
            {
                "trace_id": self.trace_id,
                "tool_name": tool_name,
                "status": status,
                "message": message,
                "payload": payload or {},
            }
        )

    def parallel_event(
        self,
        *,
        block: str,
        nodes: list[dict[str, Any]],
        overlap_ms: float,
        status: str = "success",
    ) -> dict[str, Any]:
        return self.emit(
            {
                "trace_id": self.trace_id,
                "event_type": "parallel_block",
                "block": block,
                "status": status,
                "nodes": nodes,
                "overlap_ms": overlap_ms,
            }
        )


def build_logger(trace_id: str, log_dir: str = "workspace/logs") -> JsonLogger:
    return JsonLogger(trace_id=trace_id, log_dir=log_dir)
