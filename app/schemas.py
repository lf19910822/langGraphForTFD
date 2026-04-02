from __future__ import annotations

from pathlib import Path
from typing import Any, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class BaseToolInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class BaseToolResult(BaseModel):
    ok: bool
    tool_name: str
    data: dict[str, Any] = Field(default_factory=dict)
    error: Optional[str] = None


class StaticAnalyzeInput(BaseToolInput):
    file_path: str

    @field_validator("file_path")
    @classmethod
    def validate_file_path(cls, value: str) -> str:
        if not value:
            raise ValueError("file_path must not be empty")
        path = Path(value)
        if not path.exists():
            raise ValueError(f"file does not exist: {value}")
        if not path.is_file():
            raise ValueError(f"path is not a file: {value}")
        return value


class BugLocateInput(StaticAnalyzeInput):
    pass


class SecurityScanInput(StaticAnalyzeInput):
    pass


class PatchApplyInput(BaseToolInput):
    source_file: str
    patch_text: str
    output_file: str

    @field_validator("source_file")
    @classmethod
    def validate_source_file(cls, value: str) -> str:
        if not value:
            raise ValueError("source_file must not be empty")
        path = Path(value)
        if not path.exists():
            raise ValueError(f"source file does not exist: {value}")
        if not path.is_file():
            raise ValueError(f"source path is not a file: {value}")
        return value

    @field_validator("patch_text")
    @classmethod
    def validate_patch_text(cls, value: str) -> str:
        if not value:
            raise ValueError("patch_text must not be empty")
        return value

    @field_validator("output_file")
    @classmethod
    def validate_output_file(cls, value: str) -> str:
        if not value:
            raise ValueError("output_file must not be empty")
        return value


class TestGenerateInput(BaseToolInput):
    source_file: str
    output_file: str
    bug_summary: str = ""

    @field_validator("source_file")
    @classmethod
    def validate_source_file(cls, value: str) -> str:
        if not value:
            raise ValueError("source_file must not be empty")
        path = Path(value)
        if not path.exists():
            raise ValueError(f"source file does not exist: {value}")
        if not path.is_file():
            raise ValueError(f"source path is not a file: {value}")
        return value

    @field_validator("output_file")
    @classmethod
    def validate_output_file(cls, value: str) -> str:
        if not value:
            raise ValueError("output_file must not be empty")
        return value


class TestRunInput(BaseToolInput):
    test_file: str
    working_directory: Optional[str] = None
    mock_mode: bool = False

    @field_validator("test_file")
    @classmethod
    def validate_test_file(cls, value: str) -> str:
        if not value:
            raise ValueError("test_file must not be empty")
        path = Path(value)
        if not path.exists():
            raise ValueError(f"test file does not exist: {value}")
        if not path.is_file():
            raise ValueError(f"path is not a file: {value}")
        return value


class ToolRejection(BaseModel):
    tool_name: str
    reason: str
    payload: dict[str, Any]


class HumanDecisionInput(BaseToolInput):
    decision: Literal["approve", "reject"]
    comment: str = ""
