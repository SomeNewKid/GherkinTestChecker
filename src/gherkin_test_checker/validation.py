"""Domain models for Gherkin validation."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from gherkin_test_checker.models import Feature, StepKeyword


class ValidationSeverity(StrEnum):
    ERROR = "error"
    WARNING = "warning"


class ValidationCode(StrEnum):
    F001 = "Feature missing"
    F002 = "Feature must include a name"
    F003 = "Feature must include at least one scenario"
    S002 = "Scenario must include a name"
    S003 = "Scenario must include a Given step"
    S004 = "Scenario must include a When step"
    S005 = "Scenario must include a Then step"
    S006 = "Scenario must have Given, When, Then steps in order"
    S007 = "Scenario had an invalid step keyword"


@dataclass(frozen=True)
class ValidationIssue:
    severity: ValidationSeverity
    code: str
    message: str | None = None


def validate_feature(feature: Feature) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []

    if feature.name is None:
        issues.append(
            ValidationIssue(severity=ValidationSeverity.ERROR, code=ValidationCode.F001)
        )
    elif not feature.name:
        issues.append(
            ValidationIssue(severity=ValidationSeverity.ERROR, code=ValidationCode.F002)
        )

    if not feature.scenarios:
        issues.append(
            ValidationIssue(severity=ValidationSeverity.ERROR, code=ValidationCode.F003)
        )

    for scenario in feature.scenarios:
        if not scenario.name:
            issues.append(
                ValidationIssue(
                    severity=ValidationSeverity.ERROR, code=ValidationCode.S002
                )
            )

        index_of_given_step = -1
        index_of_when_step = -1
        index_of_then_step = -1
        index_of_unknown_step = -1

        for index, step in enumerate(scenario.steps):
            if step.keyword == StepKeyword.GIVEN:
                index_of_given_step = index
            elif step.keyword == StepKeyword.WHEN:
                index_of_when_step = index
            elif step.keyword == StepKeyword.THEN:
                index_of_then_step = index
            elif step.keyword == StepKeyword.UNKNOWN:
                index_of_unknown_step = index

        if index_of_given_step < 0:
            issues.append(
                ValidationIssue(
                    severity=ValidationSeverity.ERROR, code=ValidationCode.S003
                )
            )

        if index_of_when_step < 0:
            issues.append(
                ValidationIssue(
                    severity=ValidationSeverity.ERROR, code=ValidationCode.S004
                )
            )

        if index_of_then_step < 0:
            issues.append(
                ValidationIssue(
                    severity=ValidationSeverity.ERROR, code=ValidationCode.S005
                )
            )

        if (
            index_of_given_step > -1
            and index_of_when_step > -1
            and index_of_then_step > -1
        ):
            if (
                index_of_given_step >= index_of_when_step
                or index_of_given_step >= index_of_when_step
                or index_of_when_step >= index_of_then_step
            ):
                issues.append(
                    ValidationIssue(
                        severity=ValidationSeverity.ERROR, code=ValidationCode.S006
                    )
                )

        if index_of_unknown_step > -1:
            issues.append(
                ValidationIssue(
                    severity=ValidationSeverity.ERROR, code=ValidationCode.S007
                )
            )

    return issues
