
import ast


def analyze_dependencies(source: str) -> dict:
    """
    Extract function-to-function call relationships
    from Python source code.

    This performs static analysis only.
    It does not execute the source code.
    """

    tree = ast.parse(source)

    function_names = {
        node.name
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }

    dependencies = []

    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue

        called_functions = set()

        for child in ast.walk(node):
            if not isinstance(child, ast.Call):
                continue

            if isinstance(child.func, ast.Name):
                called_name = child.func.id

            elif isinstance(child.func, ast.Attribute):
                called_name = child.func.attr

            else:
                continue

            if called_name in function_names:
                called_functions.add(called_name)

        dependencies.append({
            "function": node.name,
            "calls": sorted(called_functions),
        })

    return {
        "dependencies": dependencies
    }
