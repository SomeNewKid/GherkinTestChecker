from __future__ import annotations

from pathlib import Path

from gherkin_test_checker.models import Feature, Scenario, Step, StepKeyword

FEATURE_PREFIX = "Feature:"
SCENARIO_PREFIX = "Scenario:"
EXAMPLE_PREFIX = "Example:"
GIVEN_KEYWORD = "Given"
WHEN_KEYWORD = "When"
THEN_KEYWORD = "Then"
AND_KEYWORD = "And"
BUT_KEYWORD = "But"


def parse_gherkin_document(file_name: str) -> Feature:
    """Parse the named file and return a Feature"""
    if not file_name.strip():
        raise ValueError("File name cannot be empty.")

    root_directory = Path.cwd()
    files_directory = root_directory / "files"
    file_location = files_directory / file_name

    if not file_location.exists():
        raise ValueError(f"File does not exist: {file_name}")

    if file_location.suffix != ".feature":
        raise ValueError(f"File must have .feature extension: {file_name}")

    with open(file_location, encoding="utf-8") as file:
        content = file.read()

    if not content.strip():
        raise ValueError(f"File was empty: {file_name}")

    return parse_gherkin_string(content)


def parse_gherkin_string(gherkin: str) -> Feature:
    feature_name = None
    lines = gherkin.splitlines()
    remaining_lines: list[str] = []

    for line in lines:
        line = line.strip()
        if not line:
            continue

        if line.startswith("#"):
            continue

        if line.startswith(FEATURE_PREFIX):
            if feature_name is None:
                feature_name = line[len(FEATURE_PREFIX) :].strip()
            continue

        remaining_lines.append(line)

    scenarios = _parse_scenarios(remaining_lines)

    return Feature(name=feature_name, scenarios=scenarios)


def _parse_scenarios(remaining_lines: list[str]) -> list[Scenario]:
    scenarios: list[Scenario] = []
    scenario_name = None
    scenario_lines = []

    for line in remaining_lines:
        if line.startswith(SCENARIO_PREFIX) or line.startswith(EXAMPLE_PREFIX):
            capture_name = (
                line[len(SCENARIO_PREFIX) :].strip()
                if line.startswith(SCENARIO_PREFIX)
                else line[len(EXAMPLE_PREFIX) :].strip()
            )
            if scenario_name is None:
                scenario_name = capture_name
                continue
            else:
                steps: list[Step] = _parse_steps(scenario_lines)
                scenario = Scenario(name=scenario_name, steps=steps)
                scenarios.append(scenario)
                scenario_name = capture_name
                scenario_lines = []
        elif scenario_name is not None:
            scenario_lines.append(line)

    if scenario_name is not None:
        steps: list[Step] = _parse_steps(scenario_lines)
        scenario = Scenario(name=scenario_name, steps=steps)
        scenarios.append(scenario)

    return scenarios


def _parse_steps(scenario_lines: list[str]) -> list[Step]:
    steps: list[Step] = []

    for line in scenario_lines:
        step: Step = _parse_step(line)
        steps.append(step)

    return steps


def _parse_step(line: str) -> Step:
    first = line.split(maxsplit=1)[0]
    remaining = line[len(first) :].strip()
    keyword: StepKeyword = _get_keyword(first)
    return Step(keyword=keyword, text=remaining)


def _get_keyword(value: str) -> StepKeyword:
    # Gherkin is case sensitive
    # https://cucumber.io/docs/gherkin/reference/
    match value:
        case StepKeyword.GIVEN:
            return StepKeyword.GIVEN
        case StepKeyword.WHEN:
            return StepKeyword.WHEN
        case StepKeyword.THEN:
            return StepKeyword.THEN
        case StepKeyword.AND:
            return StepKeyword.AND
        case StepKeyword.BUT:
            return StepKeyword.BUT
        case StepKeyword.STAR:
            return StepKeyword.STAR
        case _:
            return StepKeyword.UNKNOWN
