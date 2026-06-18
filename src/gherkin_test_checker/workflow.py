"""BeeAI workflow for Gherkin validation."""

from __future__ import annotations

from pathlib import Path
from typing import Literal, TypeAlias

from beeai_framework.workflows import Workflow, WorkflowReservedStepName
from pydantic import BaseModel, ConfigDict, Field

from gherkin_test_checker.gherkin import parse_gherkin_string
from gherkin_test_checker.models import Feature
from gherkin_test_checker.validation import ValidationIssue, ValidationSeverity
from gherkin_test_checker.validation import validate_feature as validate_parsed_feature

WorkflowStep: TypeAlias = Literal[
    "read_document",
    "parse_feature",
    "validate_feature",
    "summarize_result",
]


class GherkinWorkflowState(BaseModel):
    """State passed between Gherkin validation workflow steps."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    file_name: str | None = None
    document_text: str = ""
    feature: Feature | None = None
    issues: list[ValidationIssue] = Field(default_factory=list)
    summary: str = ""
    exit_code: int = 0


def build_gherkin_workflow() -> Workflow[GherkinWorkflowState, WorkflowStep]:
    """Build the BeeAI workflow for validating a Gherkin document."""
    workflow = Workflow[GherkinWorkflowState, WorkflowStep](
        name="GherkinWorkflowValidation",
        schema=GherkinWorkflowState,
    )

    workflow.add_step("read_document", read_document)
    workflow.add_step("parse_feature", parse_feature)
    workflow.add_step("validate_feature", validate_feature)
    workflow.add_step("summarize_result", summarize_result)

    return workflow


def read_document(state: GherkinWorkflowState) -> WorkflowStep:
    """Load the Gherkin document text from disk"""
    if state.document_text:
        return "parse_feature"

    if not state.file_name:
        raise ValueError("A file path or document text must be provided.")

    root_directory = Path.cwd()
    files_directory = root_directory / "files"
    file_location = files_directory / state.file_name

    if not file_location.exists():
        raise ValueError("The specified file does not exist.")

    if not file_location.suffix == ".feature":
        raise ValueError("The specified file must use the .feature extension.")

    state.document_text = file_location.read_text(encoding="utf-8")

    return "parse_feature"


def parse_feature(state: GherkinWorkflowState) -> WorkflowStep:
    """Parse the Gherkin document text into a Feature."""
    if not state.document_text:
        raise ValueError("Specified file had no content.")

    state.feature = parse_gherkin_string(state.document_text)

    return "validate_feature"


def validate_feature(state: GherkinWorkflowState) -> WorkflowStep:
    """Validate the parsed Feature."""
    if state.feature is None:
        raise ValueError("Feature has not been parsed.")

    state.issues = validate_parsed_feature(state.feature)

    return "summarize_result"


def summarize_result(state: GherkinWorkflowState) -> WorkflowReservedStepName:
    """Summarize validation issues for CLI output."""
    error_count = _count_issues(state, ValidationSeverity.ERROR)
    warning_count = _count_issues(state, ValidationSeverity.WARNING)

    if error_count > 0:
        state.summary = _format_summary(
            "invalid", error_count, warning_count, state.issues
        )
        state.exit_code = 1
    elif warning_count > 0:
        state.summary = _format_summary(
            "valid_with_warnings", error_count, warning_count, state.issues
        )
        state.exit_code = 0
    else:
        state.summary = "valid: 0 errors, 0 warnings"
        state.exit_code = 0

    return Workflow.END


def _count_issues(state: GherkinWorkflowState, severity: ValidationSeverity) -> int:
    return sum(issue.severity == severity for issue in state.issues)


def _format_summary(
    status: str, error_count: int, warning_count: int, issues: list[ValidationIssue]
) -> str:
    error_s = "" if error_count == 1 else "s"
    warning_s = "" if warning_count == 1 else "s"
    lines = [
        f"{status}: {error_count} error{error_s}, {warning_count} warning{warning_s}",
        "",
    ]

    for issue in issues:
        severity = "ERROR" if issue.severity == ValidationSeverity.ERROR else "WARN"
        join = ":" if issue.message else ""
        message = issue.message if issue.message else ""
        lines.append(f"{severity} {issue.code}{join}{message}".strip())

    return "\n".join(lines)
