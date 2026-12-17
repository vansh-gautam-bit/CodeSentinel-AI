from app.generation.context_builder import build_function_context


def test_context_builder_matches_test_to_implementation():
    implementation = {
        "functions": [
            {
                "name": "is_within_budget",
                "arguments": ["expense", "budget"],
                "docstring": "Check whether an expense fits the budget.",
            }
        ]
    }

    test_analysis = {
        "tests": [
            {
                "name": "test_expense_equal_to_budget",
                "function_calls": [
                    {"name": "is_within_budget", "line": 5}
                ],
                "assertions": [
                    {
                        "expression": (
                            "is_within_budget(100, 100) is True"
                        )
                    }
                ],
            }
        ]
    }

    result = build_function_context(
        implementation,
        test_analysis,
    )

    assert result["total_functions"] == 1

    context = result["functions"][0]

    assert context["function"] == "is_within_budget"
    assert context["parameters"] == ["expense", "budget"]
    assert len(context["existing_tests"]) == 1
    assert (
        context["evidence_status"]
        == "existing_test_evidence"
    )


def test_context_builder_identifies_missing_test_evidence():
    implementation = {
        "functions": [
            {
                "name": "calculate_tax",
                "arguments": ["amount"],
                "docstring": None,
            }
        ]
    }

    result = build_function_context(
        implementation,
        {"tests": []},
    )

    context = result["functions"][0]

    assert context["existing_tests"] == []
    assert (
        context["evidence_status"]
        == "no_matching_test_evidence"
    )
