def detect_coverage_gaps(
    function_name: str,
    candidate_cases: list,
    test_analysis: dict,
) -> dict:
    """
    Compare requirement-provided candidate cases with
    structured assertions extracted from existing tests.

    Does not invent expected behavior or execute code.
    """

    tested_cases = []

    for test in test_analysis.get("tests", []):
        for assertion in test.get("structured_assertions", []):
            if assertion.get("function") != function_name:
                continue

            arguments = assertion.get("arguments", [])
            expected = assertion.get("expected", {})

            # Only compare fully extracted literal values.
            if any(arg.get("value_type") != "literal"
                   for arg in arguments):
                continue

            if expected.get("value_type") != "literal":
                continue

            tested_cases.append({
                "arguments": [
                    arg.get("value") for arg in arguments
                ],
                "operator": assertion.get("operator"),
                "expected": expected.get("value"),
                "test_name": test.get("name"),
            })

    tested_keys = {
        (
            tuple(case["arguments"]),
            case["operator"],
            case["expected"],
        )
        for case in tested_cases
    }

    covered = []
    gaps = []

    for candidate in candidate_cases:
        key = (
            tuple(candidate["arguments"]),
            candidate["operator"],
            candidate["expected"],
        )

        if key in tested_keys:
            covered.append(candidate)
        else:
            gaps.append(candidate)

    return {
        "function": function_name,
        "candidate_count": len(candidate_cases),
        "covered_count": len(covered),
        "gap_count": len(gaps),
        "covered_cases": covered,
        "candidate_gaps": gaps,
        "status": (
            "complete"
            if not gaps
            else "candidate_gaps_found"
        ),
    }
