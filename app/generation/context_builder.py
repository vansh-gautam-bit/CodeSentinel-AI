def build_function_context(
    implementation_analysis: dict,
    test_analysis: dict,
) -> dict:
    """
    Build an evidence-backed context for implementation functions.

    Uses existing static analysis results.
    Does not infer or invent expected behavior.
    """

    implementation_functions = implementation_analysis.get(
        "functions", []
    )

    test_functions = test_analysis.get("tests", [])

    contexts = []

    for function in implementation_functions:
        function_name = function.get("name")

        related_tests = []

        for test in test_functions:
            calls = test.get("function_calls", [])

            matched_calls = [
                call
                for call in calls
                if call.get("name") == function_name
            ]

            if not matched_calls:
                continue

            related_tests.append({
                "test_name": test.get("name"),
                "assertions": [
                    assertion.get("expression")
                    for assertion in test.get("assertions", [])
                ],
                "structured_assertions": test.get(
                    "structured_assertions", []
                ),
                "matched_calls": matched_calls,
                 "evidence_scope": "same_test_function",
            })

        contexts.append({
            "function": function_name,
            "parameters": function.get("arguments", []),
            "docstring": function.get("docstring"),
            "existing_tests": related_tests,
            "evidence_status": (
                "existing_test_evidence"
                if related_tests
                else "no_matching_test_evidence"
            ),
        })

    return {
        "total_functions": len(contexts),
        "functions": contexts,
    }
