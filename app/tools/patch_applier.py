from __future__ import annotations

from pathlib import Path

from app.logger import JsonLogger
from app.schemas import PatchApplyInput
from app.tools.base import safe_invoke_tool


def _run_patch_applier(payload: PatchApplyInput) -> dict[str, object]:
    source_text = Path(payload.source_file).read_text(encoding="utf-8")
    output_path = Path(payload.output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    patched_text = (
        source_text
        + "\n\n# Placeholder patch applied by scaffold tool.\n"
        + payload.patch_text
        + "\n"
    )
    output_path.write_text(patched_text, encoding="utf-8")
    return {"output_file": str(output_path), "changed": True}


def apply_patch(source_file: str, patch_text: str, output_file: str, logger: JsonLogger | None = None):
    return safe_invoke_tool(
        "patch_applier",
        PatchApplyInput,
        {
            "source_file": source_file,
            "patch_text": patch_text,
            "output_file": output_file,
        },
        _run_patch_applier,
        logger=logger,
    )
