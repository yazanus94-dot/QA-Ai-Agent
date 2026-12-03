import pytest

from agent import (
    clean_text,
    generate_test_cases,
    normalise_category,
    normalise_priority,
    normalise_steps,
    normalise_test_case,
)


def test_clean_text_handles_empty_and_non_string_values():
    assert clean_text(None) == "Not specified"
    assert clean_text("   ") == "Not specified"
    assert clean_text(42) == "42"


def test_normalise_category_accepts_aliases():
    assert normalise_category("happy path") == "Positive"
    assert normalise_category("negative_testing") == "Negative"
    assert normalise_category("edge cases") == "Edge Case"
    assert normalise_category("unknown") == "Positive"


def test_normalise_priority_maps_common_values():
    assert normalise_priority("critical") == "High"
    assert normalise_priority("p3") == "Low"
    assert normalise_priority("anything else") == "Medium"


def test_normalise_steps_accepts_list_and_string():
    assert normalise_steps([" Open cart ", ""]) == ["Open cart"]
    assert normalise_steps("Step 1\nStep 2") == ["Step 1", "Step 2"]
    assert normalise_steps(None) == ["Execute the described test scenario."]


def test_normalise_test_case_builds_structured_case():
    case = normalise_test_case(
        {
            "test_scenario": "Pay with a valid card",
            "category": "positive",
            "precondition": "Cart contains one item",
            "steps": ["Open checkout", "Pay"],
            "expected": "Order is created",
            "priority": "high",
        },
        1,
    )
    assert case["id"] == "TC-001"
    assert case["category"] == "Positive"
    assert case["scenario"] == "Pay with a valid card"
    assert case["preconditions"] == "Cart contains one item"
    assert case["expected_result"] == "Order is created"
    assert case["priority"] == "High"


def test_normalise_test_case_rejects_missing_scenario():
    assert normalise_test_case({"category": "Positive"}, 1) is None


def test_generate_test_cases_rejects_empty_story_without_network():
    with pytest.raises(ValueError, match="Please enter a user story"):
        generate_test_cases("   ")
