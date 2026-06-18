"""Tests for validating parsed Gherkin features."""

from __future__ import annotations

from textwrap import dedent

from gherkin_test_checker.gherkin import parse_gherkin_string
from gherkin_test_checker.validation import (
    ValidationCode,
    ValidationIssue,
    validate_feature,
)


def test_validate_feature_returns_no_issues_for_valid_document() -> None:
    """Validate a feature with one complete Given/When/Then scenario."""
    feature = parse_gherkin_string(
        dedent(
            """
            Feature: Shopping basket

              Scenario: Add an item
                Given an empty basket
                When I add a book
                Then the basket contains a book
            """
        )
    )

    issues = validate_feature(feature)

    assert issues == []


def test_validate_feature_reports_f001_when_feature_is_missing() -> None:
    """Validate that a document must include a feature."""
    feature = parse_gherkin_string(
        dedent(
            """
            Scenario: Add an item
              Given an empty basket
              When I add a book
              Then the basket contains a book
            """
        )
    )

    issues = validate_feature(feature)

    assert _issue_codes(issues) == [ValidationCode.F001]


def test_validate_feature_reports_f002_when_feature_has_no_name() -> None:
    """Validate that a feature must have a name."""
    feature = parse_gherkin_string(
        dedent(
            """
            Feature:

              Scenario: Add an item
                Given an empty basket
                When I add a book
                Then the basket contains a book
            """
        )
    )

    issues = validate_feature(feature)

    assert _issue_codes(issues) == [ValidationCode.F002]


def test_validate_feature_reports_f003_when_feature_has_no_scenarios() -> None:
    """Validate that a feature must include at least one scenario."""
    feature = parse_gherkin_string(
        dedent(
            """
            Feature: Shopping basket
            """
        )
    )

    issues = validate_feature(feature)

    assert _issue_codes(issues) == [ValidationCode.F003]


def test_validate_feature_reports_s002_when_scenario_has_no_name() -> None:
    """Validate that a scenario must have a name."""
    feature = parse_gherkin_string(
        dedent(
            """
            Feature: Shopping basket

              Scenario:
                Given an empty basket
                When I add a book
                Then the basket contains a book
            """
        )
    )

    issues = validate_feature(feature)

    assert _issue_codes(issues) == [ValidationCode.S002]


def test_validate_feature_reports_s003_when_scenario_has_no_given_step() -> None:
    """Validate that a scenario must include a Given step."""
    feature = parse_gherkin_string(
        dedent(
            """
            Feature: Shopping basket

              Scenario: Add an item
                When I add a book
                Then the basket contains a book
            """
        )
    )

    issues = validate_feature(feature)

    assert _issue_codes(issues) == [ValidationCode.S003]


def test_validate_feature_reports_s004_when_scenario_has_no_when_step() -> None:
    """Validate that a scenario must include a When step."""
    feature = parse_gherkin_string(
        dedent(
            """
            Feature: Shopping basket

              Scenario: Add an item
                Given an empty basket
                Then the basket contains a book
            """
        )
    )

    issues = validate_feature(feature)

    assert _issue_codes(issues) == [ValidationCode.S004]


def test_validate_feature_reports_s005_when_scenario_has_no_then_step() -> None:
    """Validate that a scenario must include a Then step."""
    feature = parse_gherkin_string(
        dedent(
            """
            Feature: Shopping basket

              Scenario: Add an item
                Given an empty basket
                When I add a book
            """
        )
    )

    issues = validate_feature(feature)

    assert _issue_codes(issues) == [ValidationCode.S005]


def test_validate_feature_reports_s006_when_steps_are_out_of_order() -> None:
    """Validate that Given, When, and Then steps must appear in order."""
    feature = parse_gherkin_string(
        dedent(
            """
            Feature: Shopping basket

              Scenario: Add an item
                When I add a book
                Given an empty basket
                Then the basket contains a book
            """
        )
    )

    issues = validate_feature(feature)

    assert _issue_codes(issues) == [ValidationCode.S006]


def test_validate_feature_reports_s007_when_scenario_has_unknown_step_keyword() -> None:
    """Validate that scenario steps must use supported step keywords."""
    feature = parse_gherkin_string(
        dedent(
            """
            Feature: Shopping basket

              Scenario: Add an item
                Given an empty basket
                When I add a book
                While on the specials page
                Then the basket contains a book
            """
        )
    )

    issues = validate_feature(feature)

    assert _issue_codes(issues) == [ValidationCode.S007]


def _issue_codes(issues: list[ValidationIssue]) -> list[ValidationCode | str]:
    return [issue.code for issue in issues]
