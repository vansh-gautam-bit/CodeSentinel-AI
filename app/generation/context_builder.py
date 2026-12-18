from app.analysis.coverage_gap_analyzer import detect_coverage_gaps


def build_function_context(
    implementation_analysis: dict,
    test_analysis: dict,
    candidate_cases: dict | None = None,
) -> dict:
    """
    Build an evidence-backed context for implementation functions.

    Uses existing static analysis results.
    Does not infer or invent expected behavior.

    candidate_cases:
        Optional mapping of function names to requirement-provided
        candidate scenarios.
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

        function_context = {
            "function": function_name,
            "parameters": function.get("arguments", []),
            "docstring": function.get("docstring"),
            "existing_tests": related_tests,
            "evidence_status": (
                "existing_test_evidence"
                if related_tests
                else "no_matching_test_evidence"
            ),
        }

       
        # Run coverage analysis only when candidate scenarios are supplied.
        if candidate_cases is not None:
            function_candidates = candidate_cases.get(function_name)

            if function_candidates is None:
                function_candidates = next(
                    (
                        cases
                        for target, cases in candidate_cases.items()
                        if target.split("(", 1)[0].strip()
                        == function_name
                    ),
                    [],
                )

            function_context["coverage_analysis"] = (
                detect_coverage_gaps(
                    function_name=function_name,
                    candidate_cases=function_candidates,
                    test_analysis=test_analysis,
                )
            )
        contexts.append(function_context)

    return {
        "total_functions": len(contexts),
        "functions": contexts,
    }