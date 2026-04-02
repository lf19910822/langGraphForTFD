from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from app.state import WorkflowState


CHECKPOINT_ROOT = Path("workspace/checkpoints")


def checkpoint_dir(trace_id: str) -> Path:
    path = CHECKPOINT_ROOT / trace_id
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_checkpoint(trace_id: str, node_name: str, state: WorkflowState) -> str:
    path = checkpoint_dir(trace_id) / f"{node_name}.json"
    payload = dict(state)
    payload["checkpoint_path"] = str(path)
    payload["last_completed_node"] = node_name
    path.write_text(json.dumps(payload, ensure_ascii=True, indent=2, default=str), encoding="utf-8")
    return str(path)


def load_checkpoint(path: str) -> WorkflowState:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def list_checkpoints(trace_id: str) -> list[Path]:
    path = CHECKPOINT_ROOT / trace_id
    if not path.exists():
        return []
    return sorted(path.glob("*.json"), key=lambda item: item.stat().st_mtime)


def latest_checkpoint(trace_id: str) -> str | None:
    checkpoints = list_checkpoints(trace_id)
    if not checkpoints:
        return None
    return str(checkpoints[-1])


def latest_state(trace_id: str) -> WorkflowState | None:
    path = latest_checkpoint(trace_id)
    if path is None:
        return None
    return load_checkpoint(path)


def next_node_after(node_name: str, node_order: Iterable[str]) -> str | None:
    order = list(node_order)
    try:
        index = order.index(node_name)
    except ValueError:
        return None
    next_index = index + 1
    if next_index >= len(order):
        return None
    return order[next_index]
