"""Command-line interface for Gherkin Test Checker."""

from __future__ import annotations

import asyncio
import sys

from gherkin_test_checker.workflow import GherkinWorkflowState, build_gherkin_workflow


def main(argv: list[str] | None = None) -> int:
    """Run the command-line interface."""
    file_name = _get_prompt(argv)
    if not file_name:
        raise SystemExit("Usage: python -m gherkin_test_checker home.feature")

    state = asyncio.run(_run_workflow(file_name))
    print(state.summary)

    return state.exit_code


def _get_prompt(argv: list[str] | None = None) -> str:
    args = sys.argv[1:] if argv is None else argv
    if not args:
        return ""

    return args[0]


async def _run_workflow(file_name: str) -> GherkinWorkflowState:
    workflow = build_gherkin_workflow()
    response = await workflow.run(GherkinWorkflowState(file_name=file_name))

    return response.state
