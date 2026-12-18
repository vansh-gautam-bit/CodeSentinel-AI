
import keyword
import re


def generate_candidate_tests(
    function_name: str,
    candidate_gaps: list,
) -> dict:
    """
    Generate pytest test code from explicit coverage gaps.

    Uses only supplied arguments, operators, and expected values.
    Does not invent test scenarios.
    """

    if not re.fullmatch(r"[A-Za-z_]\w*", function_name):
        raise ValueError("Invalid Python function name")

    if keyword.iskeyword(function_name):
        raise ValueError("Function name cannot be a Python keyword")

    supported_operators = {
        "is": "is",
        "is not": "is not",
        "==": "==",
        "!=": "!=",
        "<": "<",
        "<=": "<=",
        ">": ">",
        ">=": ">=",
    }

    generated_tests = []

    for index, case in enumerate(candidate_gaps, start=1):
        operator = case.get("operator")

        if operator not in supported_operators:
            raise ValueError(
                f"Unsupported assertion operator: {operator}"
            )

        arguments = case.get("arguments", [])
        expected = case.get("expected")

        if not isinstance(arguments, (list, tuple)):
            raise ValueError("Test arguments must be a list or tuple")

        argument_code = ", ".join(repr(arg) for arg in arguments)

        assertion = (
            f"assert {function_name}({argument_code}) "
            f"{supported_operators[operator]} {expected!r}"
        )

        generated_tests.append(assertion)

    test_code = (
        "def test_generated_candidate_cases():\n"
        + "\n".join(f"    {test}" for test in generated_tests)
        + "\n"
    )

    return {
        "function": function_name,
        "generated_count": len(generated_tests),
        "test_code": test_code,
        "status": (
            "tests_generated"
            if generated_tests
            else "no_candidate_gaps"
        ),
    }
