
import ast


class ReturnVisitor(ast.NodeVisitor):
    """Collect return statements belonging to one function."""

    def __init__(self, root_function):
        self.root_function = root_function
        self.return_lines = []

    def visit_FunctionDef(self, node):
        if node is self.root_function:
            self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node):
        if node is self.root_function:
            self.generic_visit(node)

    def visit_ClassDef(self, node):
        # Do not count returns inside nested classes.
        return

    def visit_Lambda(self, node):
        # Lambda expressions are separate from the function.
        return

    def visit_Return(self, node):
        self.return_lines.append(node.lineno)
        self.generic_visit(node)


def analyze_intent(source: str, filename: str = "<unknown>") -> dict:
    """
    Extract basic evidence about the intent and structure
    of functions in Python source code.

    This is static analysis. It does not execute the code.
    """

    tree = ast.parse(source, filename=filename)

    functions = []

    for node in ast.walk(tree):
        if not isinstance(
            node,
            (ast.FunctionDef, ast.AsyncFunctionDef),
        ):
            continue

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

        return_visitor = ReturnVisitor(node)
        return_visitor.visit(node)

        functions.append({
            "name": node.name,
            "parameters": arguments,
            "docstring": ast.get_docstring(node),
            "has_return": bool(return_visitor.return_lines),
            "return_lines": return_visitor.return_lines,
            "is_async": isinstance(node, ast.AsyncFunctionDef),
            "line": node.lineno,
        })

    return {
        "filename": filename,
        "functions": functions,
    }
