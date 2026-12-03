import pytest

from requirement_analyzer import (
    analyze_requirement,
    normalise_issue_list,
    normalise_question_list,
    normalise_requirement_result,
    normalise_scenarios,
    safe_list,
    safe_text,
)


def test_safe_helpers_handle_unexpected_values():
    assert safe_text(None) == ""
    assert safe_text(False) == "False"
    assert safe_list("not a list") == []
    assert safe_list([1, 2]) == [1, 2]


def test_normalise_issue_list_accepts_strings_and_assigns_ids():
    issues = normalise_issue_list(["Missing refund window"], "GAP")
    assert len(issues) == 1
    assert issues[0]["gap_id"] == "GAP-001"
    assert issues[0]["title"] == "Requirement finding"
    assert issues[0]["observation"] == "Missing refund window"


def test_normalise_question_list_keeps_related_gap_ids():
    questions = normalise_question_list([{"question": "What is the refund window?", "related_gap_ids": ["GAP-001"]}])
    assert questions[0]["question_id"] == "Q-001"
    assert questions[0]["related_gap_ids"] == ["GAP-001"]


def test_normalise_scenarios_always_returns_four_categories():
    scenarios = normalise_scenarios({"positive": ["valid order"]})
    assert scenarios["positive"][0]["scenario"] == "valid order"
    assert scenarios["negative"] == []
    assert scenarios["boundary"] == []
    assert scenarios["edge_cases"] == []


def test_normalise_requirement_result_fills_defaults():
    result = normalise_requirement_result({})
    assert result["readiness"] == "Not Ready"
    assert result["requirement_gaps"] == []
    assert result["test_scenarios"] == {
        "positive": [],
        "negative": [],
        "boundary": [],
        "edge_cases": [],
    }


def test_normalise_requirement_result_rejects_invalid_readiness():
    result = normalise_requirement_result({"readiness": "Maybe"})
    assert result["readiness"] == "Partially Ready"


def test_analyze_requirement_rejects_blank_input_without_network():
    with pytest.raises(ValueError, match="Please enter a user story"):
        analyze_requirement("   ")
