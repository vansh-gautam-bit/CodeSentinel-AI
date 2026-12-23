
import keyword
import re

SUPPORTED_EXCEPTIONS = {
    "ValueError",
    "TypeError",
    "ZeroDivisionError",
}


def generate_candidate_tests(
    function_name: str,
    candidate_gaps: list,
) -> dict:
    """
    Generate pytest tests from explicit requirement coverage gaps.
    Supports comparison assertions and expected exceptions.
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
    requires_pytest = False

    for index, case in enumerate(candidate_gaps, start=1):
        operator = case.get("operator")
        arguments = case.get("arguments", [])

        if not isinstance(arguments, (list, tuple)):
            raise ValueError(
                "Test arguments must be a list or tuple"
            )

        argument_code = ", ".join(
            repr(arg) for arg in arguments
        )

        call = f"{function_name}({argument_code})"

        if operator == "raises":
            exception_name = case.get("expected_exception")

            if exception_name not in SUPPORTED_EXCEPTIONS:
                raise ValueError(
                    f"Unsupported expected exception: {exception_name}"
                )

            requires_pytest = True

            generated_tests.append(
                f"def test_generated_candidate_{index}():\n"
                f"    with pytest.raises({exception_name}):\n"
                f"        {call}"
            )
            continue

        if operator not in supported_operators:
            raise ValueError(
                f"Unsupported assertion operator: {operator}"
            )

        expected = case.get("expected")

        generated_tests.append(
            f"def test_generated_candidate_{index}():\n"
            f"    assert {call} "
            f"{supported_operators[operator]} {expected!r}"
        )

    imports = "import pytest\n\n" if requires_pytest else ""

    test_code = imports + "\n\n".join(generated_tests)

    if test_code:
        test_code += "\n"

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
