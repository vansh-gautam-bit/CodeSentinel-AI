
import ast


def get_call_name(node: ast.AST) -> str | None:
    """Return the name of a function call without executing it."""

    if isinstance(node, ast.Name):
        return node.id

    if isinstance(node, ast.Attribute):
        return node.attr

    return None


def extract_value(node: ast.AST) -> dict:
    """
    Extract a literal value when safe.

    Dynamic expressions are preserved as source text.
    """

    try:
        value = ast.literal_eval(node)
        return {
            "value": value,
            "value_type": "literal",
        }
    except (ValueError, TypeError, SyntaxError):
        return {
            "value": None,
            "value_type": "expression",
            "expression": ast.unparse(node),
        }


def analyze_assertion(node: ast.Assert) -> dict:
    """Extract structured evidence from one assert statement."""

    expression = ast.unparse(node.test)

    result = {
        "line": node.lineno,
        "expression": expression,
        "function": None,
        "arguments": [],
        "operator": None,
        "expected": None,
        "assertion_kind": "unsupported",
    }

    # Handle assertions such as: assert calculate(10) == 20
    if isinstance(node.test, ast.Compare):
        left = node.test.left

        if not isinstance(left, ast.Call):
            return result

        result["function"] = get_call_name(left.func)
        result["arguments"] = [
            extract_value(argument)
            for argument in left.args
        ]

        if len(node.test.ops) == 1:
            operator = node.test.ops[0]

            operator_names = {
                ast.Eq: "==",
                ast.NotEq: "!=",
                ast.Is: "is",
                ast.IsNot: "is not",
                ast.Lt: "<",
                ast.LtE: "<=",
                ast.Gt: ">",
                ast.GtE: ">=",
                ast.In: "in",
                ast.NotIn: "not in",
            }

            result["operator"] = operator_names.get(
                type(operator),
                "unknown",
            )

            result["expected"] = extract_value(
                node.test.comparators[0]
            )

            result["assertion_kind"] = "comparison"

        return result

    # Handle assertions such as: assert validate_input("hello")
    if isinstance(node.test, ast.Call):
        result["function"] = get_call_name(node.test.func)
        result["arguments"] = [
            extract_value(argument)
            for argument in node.test.args
        ]
        result["operator"] = "truthy"
        result["expected"] = {
            "value": True,
            "value_type": "inferred_assertion_semantics",
        }
        result["assertion_kind"] = "truthiness"

    return result


def analyze_assertions(
    source: str,
    filename: str = "<unknown>",
) -> dict:
    """
    Extract structured assertion evidence from Python source.

    Static analysis only. Source code is never executed.
    """

    tree = ast.parse(source, filename=filename)

    assertions = [
        analyze_assertion(node)
        for node in ast.walk(tree)
        if isinstance(node, ast.Assert)
    ]

    assertions.sort(key=lambda item: item["line"])

    return {
        "filename": filename,
        "total_assertions": len(assertions),
        "assertions": assertions,
    }
