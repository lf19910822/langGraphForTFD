from __future__ import annotations

import shutil
import time
from pathlib import Path

from app.logger import build_logger
from app.state import WorkflowState
from app.tools.patch_applier import apply_patch as run_patch_applier


def apply_fix_node(state: WorkflowState) -> WorkflowState:
    trace_id = state["trace_id"]
    retry_count = state.get("retry_count", 0)
    logger = build_logger(trace_id)
    started = time.perf_counter()

    input_file = Path(state["input_file"])
    workspace_input_dir = Path("workspace/input")
    workspace_input_dir.mkdir(parents=True, exist_ok=True)
    working_file = Path(state.get("working_file") or workspace_input_dir / input_file.name)

    if not working_file.exists():
        shutil.copyfile(input_file, working_file)

    output_path = Path("workspace/patched") / input_file.name
    result = run_patch_applier(
        str(working_file),
        state.get("patch_text", "# no patch provided"),
        str(output_path),
        logger=logger,
    )
    status = "success" if result.ok else "error"

    logger.node_event(
        node="apply_fix",
        status=status,
        duration_ms=int((time.perf_counter() - started) * 1000),
        input_summary=f"working_file={working_file}",
        output_summary=f"patched_file={result.data.get('output_file', '') or output_path}",
        retry_count=retry_count,
    )
    return {
        "working_file": result.data.get("output_file", str(output_path)) if result.ok else str(working_file),
        "current_code": output_path.read_text(encoding="utf-8") if result.ok else "",
        "error_message": result.error,
    }
