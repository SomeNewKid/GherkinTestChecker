# Gherkin Test Checker

Gherkin Test Checker is a small Python command-line sample for exploring
non-agent workflows in the BeeAI framework. It reads a local `.feature` file,
parses a deliberately small subset of Gherkin, validates the parsed feature,
and prints a short validation summary.

> [!WARNING]
> This is an experimental project and should not be considered production-ready.

The project was created to learn how BeeAI workflows can coordinate ordinary
Python functions. The Gherkin domain is intentionally small so the workflow
state, step transitions, and validation outcomes stay visible.

## What It Does

The CLI validates `.feature` files stored in the repository's `files` directory:

```powershell
.\.venv\Scripts\python.exe -m gherkin_test_checker valid.feature
```

The BeeAI workflow then:

- reads the named `.feature` file from `files`
- parses the text into a `Feature` model
- validates the feature, scenarios, and steps
- summarizes the validation issues for console output

The workflow is non-agentic. BeeAI controls the sequence of steps and shared
state, but parsing and validation are deterministic Python code.

## Validation Rules

The validator intentionally supports only a small Gherkin subset:

- `Feature:`
- `Scenario:` and `Example:`
- `Given`, `When`, `Then`, `And`, `But`, and `*` step keywords

The current validation rules are:

- a feature must exist
- a feature must include a name
- a feature must include at least one scenario
- each scenario must include a name
- each scenario must include `Given`, `When`, and `Then` steps
- `Given`, `When`, and `Then` steps must appear in that order
- scenario steps must use a supported step keyword

This is not intended to be a complete Gherkin parser or validator. The rules
exist to provide enough structure to make the BeeAI workflow useful as a
learning exercise.

## Requirements

- Python 3.11.
- PowerShell on Windows.

## Setup

Create the virtual environment and install the project with development
dependencies:

```powershell
.\scripts\setup-dev.ps1
```

The setup script expects Python 3.11 at the path configured in
`scripts\setup-dev.ps1`.

## Running

Run the checker from the repository root:

```powershell
.\.venv\Scripts\python.exe -m gherkin_test_checker valid.feature
```

Example output:

```text
valid: 0 errors, 0 warnings
```

You can also try the sample invalid files in `files`, such as:

```powershell
.\.venv\Scripts\python.exe -m gherkin_test_checker missing_given.feature
```

## Development Checks

Run formatting, linting, type checking, and tests:

```powershell
.\scripts\check.ps1
```

This runs:

- `ruff format .`
- `ruff check .`
- `pyright`
- `pytest`

## Project Structure

```text
src/gherkin_test_checker/
  __main__.py    Package entry point for python -m gherkin_test_checker
  cli.py         Command-line entry point and workflow runner
  gherkin.py     Simple line-oriented Gherkin parser
  models.py      Feature, scenario, and step dataclasses
  validation.py  Deterministic validation rules
  workflow.py    BeeAI workflow state and step wiring

tests/
  test_gherkin.py
  test_validation.py

files/
  valid.feature
  missing_feature.feature
  missing_given.feature
  missing_then.feature

scripts/
  setup-dev.ps1
  check.ps1
```

## Notes

This project is a BeeAI workflow learning exercise, not a real compliance tool
for Gherkin documents. It does not support the full Gherkin grammar,
localization, tags, data tables, doc strings, backgrounds, or scenario outline
expansion.

The parser and validator are deliberately direct. The main design point is that
the BeeAI workflow makes each stage explicit: read, parse, validate, and
summarize.

## Third-Party Notices

This project has direct runtime dependencies on third-party Python packages,
including `beeai-framework`. See each package's PyPI license metadata for full
license and notice terms.

## License

GNU General Public License v3.0. See the `LICENSE` file for details.
