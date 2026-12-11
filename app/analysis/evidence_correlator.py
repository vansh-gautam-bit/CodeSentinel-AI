
def correlate_evidence(
    implementation_analysis: dict,
    test_analysis: dict,
) -> dict:
    """
    Connect test evidence with functions found in implementation code.

    This performs static evidence matching only.
    It does not execute code or verify whether an assertion is correct.
    """

    implementation_functions = {
        function["name"]
        for function in implementation_analysis.get("functions", [])
    }

    matched_evidence = []
    unmatched_calls = []

    for test in test_analysis.get("tests", []):
        calls = {
            call["name"]
            for call in test.get("function_calls", [])
        }

        matched_functions = sorted(
            calls.intersection(implementation_functions)
        )

        unmatched_functions = sorted(
            calls.difference(implementation_functions)
        )

        for function_name in matched_functions:
            matched_evidence.append({
                "test_name": test["name"],
                "implementation_function": function_name,
                "assertions": test.get("assertions", []),
                "evidence_scope": "same_test_function",
            })

        for function_name in unmatched_functions:
            unmatched_calls.append({
                "test_name": test["name"],
                "function": function_name,
            })

    return {
        "matched_count": len(matched_evidence),
        "unmatched_count": len(unmatched_calls),
        "matched_evidence": matched_evidence,
        "unmatched_calls": unmatched_calls,
    }
