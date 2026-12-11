import ast
from pathlib import Path


def analyze_source(source: str, filename: str = "<unknown>") -> dict:
    """
    Analyze Python source code and extract its structure.

    Extracts:
    - Imports
    - Functions and their arguments
    - Classes and their methods
    - Function calls
    """

    tree = ast.parse(source, filename=filename)

    imports = []
    functions = []
    classes = []

    for node in ast.walk(tree):

        # Extract imports
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append({
                    "module": alias.name,
                    "alias": alias.asname
                })

        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                imports.append({
                    "module": node.module,
                    "name": alias.name,
                    "alias": alias.asname
                })

        # Extract functions
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            arguments = [
                arg.arg
                for arg in (
                    node.args.posonlyargs
                    + node.args.args
                    + node.args.kwonlyargs
                )
            ]

            if node.args.vararg:
                arguments.append("*" + node.args.vararg.arg)

            if node.args.kwarg:
                arguments.append("**" + node.args.kwarg.arg)

            calls = [
                ast.unparse(child.func)
                for child in ast.walk(node)
                if isinstance(child, ast.Call)
            ]

            functions.append({
                "name": node.name,
                "arguments": arguments,
                "line": node.lineno,
                "is_async": isinstance(node, ast.AsyncFunctionDef),
                "calls": calls
            })

        # Extract classes
        elif isinstance(node, ast.ClassDef):
            methods = [
                child.name
                for child in node.body
                if isinstance(
                    child,
                    (ast.FunctionDef, ast.AsyncFunctionDef)
                )
            ]

            classes.append({
                "name": node.name,
                "line": node.lineno,
                "methods": methods
            })

    return {
        "filename": filename,
        "imports": imports,
        "functions": functions,
        "classes": classes
    }


def analyze_file(file_path: str) -> dict:
    """Read and analyze a Python file."""

    path = Path(file_path)

    source = path.read_text(encoding="utf-8")

    return analyze_source(
        source,
        filename=str(path)
    )
