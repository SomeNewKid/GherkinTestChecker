"""Domain models for Gherkin documents."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class StepKeyword(StrEnum):
    GIVEN = "Given"
    WHEN = "When"
    THEN = "Then"
    AND = "And"
    BUT = "But"
    STAR = "*"
    UNKNOWN = "Unknown"


@dataclass(frozen=True)
class Step:
    """Represents one Gherkin step line."""

    keyword: StepKeyword
    text: str


@dataclass(frozen=True)
class Scenario:
    name: str | None
    steps: list[Step]


@dataclass(frozen=True)
class Feature:
    name: str | None
    scenarios: list[Scenario]
