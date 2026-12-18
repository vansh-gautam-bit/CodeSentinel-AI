import ast
from pathlib import Path

from app.analysis.assertion_analyzer import analyze_assertion


class TestFunctionVisitor(ast.NodeVisitor):
    """Extract assertions and function calls from a test function."""

    def __init__(self):
        self.assertions = []
        self.structured_assertions = []
        self.function_calls = []

    def visit_Assert(self, node):
        self.assertions.append({
            "line": node.lineno,
            "expression": ast.unparse(node.test),
        })

        self.structured_assertions.append(
            analyze_assertion(node)
        )

        self.generic_visit(node)

    def visit_Call(self, node):
        if isinstance(node.func, ast.Name):
            name = node.func.id

        elif isinstance(node.func, ast.Attribute):
            name = node.func.attr

        else:
            name = None

        if name:
            self.function_calls.append({
                "name": name,
                "line": node.lineno,
            })

        self.generic_visit(node)


def analyze_test_source(source: str, filename: str = "<unknown>") -> dict:
    """
    Extract test functions, assertions, and function calls.

    This is static analysis. It does not execute tests.
    """

    tree = ast.parse(source, filename=filename)

    tests = []

    for node in ast.walk(tree):
        if not isinstance(
            node,
            (ast.FunctionDef, ast.AsyncFunctionDef),
        ):
            continue

        if not node.name.startswith("test_"):
            continue

        visitor = TestFunctionVisitor()
        visitor.visit(node)

        tests.append({
            "name": node.name,
            "line": node.lineno,
            "is_async": isinstance(node, ast.AsyncFunctionDef),
            "assertions": visitor.assertions,
            "structured_assertions": visitor.structured_assertions,
            "function_calls": visitor.function_calls,
        })

    return {
        "filename": filename,
        "total_tests": len(tests),
        "tests": tests,
    }


def analyze_test_file(file_path: str) -> dict:
    """Read and statically analyze a Python test file."""

    path = Path(file_path)

    source = path.read_text(encoding="utf-8")

    return analyze_test_source(
        source,
        filename=str(path),
    )
