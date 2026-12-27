"""Unit tests for the Artha risk scoring engine and input validation."""

import pytest
from pydantic import ValidationError

from risk_engine import QuizAnswers, evaluate


def _make_answers(**overrides: int) -> QuizAnswers:
    data = {f"q{i}": 2 for i in range(1, 16)}
    data.update(overrides)
    return QuizAnswers(**data)


def test_conservative_tier_boundaries() -> None:
    low = evaluate(QuizAnswers(**{f"q{i}": 1 for i in range(1, 16)}))
    assert low.score == 15
    assert low.risk_tier == "Conservative"
    assert "no_insurance" in low.flags
    assert "high_debt" not in low.flags

    boundary = evaluate(_make_answers(q1=1, q2=1, q3=1, q4=1, q5=1))
    assert boundary.score == 25
    assert boundary.risk_tier == "Conservative"


def test_moderate_tier_boundaries() -> None:
    low_mod = evaluate(_make_answers(q1=1, q2=1, q3=1, q4=1))
    assert low_mod.score == 26
    assert low_mod.risk_tier == "Moderate"

    high_mod = evaluate(_make_answers(q1=3, q2=3, q3=3, q4=3, q5=3))
    assert high_mod.score == 35
    assert high_mod.risk_tier == "Moderate"


def test_aggressive_tier_and_flags() -> None:
    low_agg = evaluate(_make_answers(q1=3, q2=3, q3=3, q4=3, q5=3, q6=3))
    assert low_agg.score == 36
    assert low_agg.risk_tier == "Aggressive"

    high = evaluate(QuizAnswers(**{f"q{i}": 3 for i in range(1, 16)}))
    assert high.score == 45
    assert high.risk_tier == "Aggressive"
    assert "high_debt" in high.flags
    assert "no_insurance" not in high.flags

    both = evaluate(_make_answers(q4=1, q7=3))
    assert both.flags == ["no_insurance", "high_debt"]


def test_quiz_answers_rejects_out_of_range_values() -> None:
    with pytest.raises(ValidationError):
        _make_answers(q1=0)
    with pytest.raises(ValidationError):
        _make_answers(q15=4)
