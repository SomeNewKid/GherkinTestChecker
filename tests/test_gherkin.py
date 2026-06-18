"""Tests for parsing Gherkin text into project models."""

from __future__ import annotations

from textwrap import dedent

from gherkin_test_checker.gherkin import parse_gherkin_string
from gherkin_test_checker.models import Feature, Scenario, Step, StepKeyword


def test_parse_gherkin_string_returns_feature_for_single_scenario() -> None:
    """Parse a feature with one scenario and Given/When/Then steps."""
    document = dedent(
        """
        Feature: Guess the word

          # Comment about the scenario
          Scenario: Breaker joins a game
            Given the Maker has started a game with the word "silky"
            When the Breaker joins the Maker's game
            Then the Breaker must guess a word with 5 characters
        """
    )

    feature = parse_gherkin_string(document)

    assert feature == Feature(
        name="Guess the word",
        scenarios=[
            Scenario(
                name="Breaker joins a game",
                steps=[
                    Step(
                        keyword=StepKeyword.GIVEN,
                        text='the Maker has started a game with the word "silky"',
                    ),
                    Step(
                        keyword=StepKeyword.WHEN,
                        text="the Breaker joins the Maker's game",
                    ),
                    Step(
                        keyword=StepKeyword.THEN,
                        text="the Breaker must guess a word with 5 characters",
                    ),
                ],
            )
        ],
    )


def test_parse_gherkin_string_returns_feature_with_multiple_scenarios() -> None:
    """Parse multiple scenarios, including Example as a scenario synonym."""
    document = dedent(
        """
        Feature: Shopping basket

          Scenario: Add an item
            Given an empty basket
            When I add a book
            Then the basket contains a book

          Example: Remove an item
            Given a basket containing a book
            When I remove the book
            Then the basket is empty
        """
    )

    feature = parse_gherkin_string(document)

    assert feature == Feature(
        name="Shopping basket",
        scenarios=[
            Scenario(
                name="Add an item",
                steps=[
                    Step(keyword=StepKeyword.GIVEN, text="an empty basket"),
                    Step(keyword=StepKeyword.WHEN, text="I add a book"),
                    Step(
                        keyword=StepKeyword.THEN,
                        text="the basket contains a book",
                    ),
                ],
            ),
            Scenario(
                name="Remove an item",
                steps=[
                    Step(
                        keyword=StepKeyword.GIVEN,
                        text="a basket containing a book",
                    ),
                    Step(keyword=StepKeyword.WHEN, text="I remove the book"),
                    Step(keyword=StepKeyword.THEN, text="the basket is empty"),
                ],
            ),
        ],
    )


def test_parse_gherkin_string_parses_all_supported_step_keywords() -> None:
    """Parse supported step keywords without applying validation rules."""
    document = dedent(
        """
        Feature: Step keywords

          Scenario: Use every supported step keyword
            Given a starting point
            And another starting point
            When something happens
            But another thing does not happen
            Then the outcome is visible
            * a free-form bullet step
        """
    )

    feature = parse_gherkin_string(document)

    assert feature == Feature(
        name="Step keywords",
        scenarios=[
            Scenario(
                name="Use every supported step keyword",
                steps=[
                    Step(keyword=StepKeyword.GIVEN, text="a starting point"),
                    Step(keyword=StepKeyword.AND, text="another starting point"),
                    Step(keyword=StepKeyword.WHEN, text="something happens"),
                    Step(
                        keyword=StepKeyword.BUT,
                        text="another thing does not happen",
                    ),
                    Step(keyword=StepKeyword.THEN, text="the outcome is visible"),
                    Step(keyword=StepKeyword.STAR, text="a free-form bullet step"),
                ],
            )
        ],
    )
