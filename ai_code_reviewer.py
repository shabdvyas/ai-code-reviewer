#!/usr/bin/env python3
"""AI Code Reviewer - static review of Python code using the ast module.

Stdlib only. Run plainly for a demo, or review a real file:
    python3 ai_code_reviewer.py your_file.py
"""
import ast
import re
import sys

MAX_LINE = 88
MAX_FUNCTION_LINES = 50
MAX_ARGS = 6


class Reviewer(ast.NodeVisitor):
    def __init__(self, source):
        self.source = source
        self.lines = source.splitlines()
        self.issues = []  # (severity, line, message)

    def add(self, severity, line, message):
        self.issues.append((severity, line, message))

    def check_lines(self):
        for i, line in enumerate(self.lines, 1):
            if len(line) > MAX_LINE:
                self.add("style", i, f"Line too long ({len(line)} > {MAX_LINE} chars)")
            if "\t" in line:
                self.add("style", i, "Tab character - use 4 spaces")
            if line.rstrip() != line:
                self.add("style", i, "Trailing whitespace")

    def visit_Module(self, node):
        if not ast.get_docstring(node):
            self.add("docs", 1, "Module has no docstring")
        self.generic_visit(node)

    def visit_FunctionDef(self, node):
        self._check_function(node)
        self.generic_visit(node)

    visit_AsyncFunctionDef = visit_FunctionDef

    def _check_function(self, node):
        if not ast.get_docstring(node):
            self.add("docs", node.lineno,
                     f"Function '{node.name}' has no docstring")
        if not re.fullmatch(r"[a-z_][a-z0-9_]*", node.name):
            self.add("naming", node.lineno,
                     f"Function '{node.name}' should be snake_case")
        length = (node.end_lineno or node.lineno) - node.lineno + 1
        if length > MAX_FUNCTION_LINES:
            self.add("complexity", node.lineno,
                     f"Function '{node.name}' is {length} lines - split it up")
        n_args = len(node.args.args) + len(node.args.kwonlyargs)
        if n_args > MAX_ARGS:
            self.add("complexity", node.lineno,
                     f"Function '{node.name}' has {n_args} arguments")
        branches = sum(isinstance(n, (ast.If, ast.For, ast.While, ast.Try,
                                       ast.BoolOp)) for n in ast.walk(node))
        if branches > 10:
            self.add("complexity", node.lineno,
                     f"Function '{node.name}' has high complexity "
                     f"({branches} branches)")

    def visit_ClassDef(self, node):
        if not ast.get_docstring(node):
            self.add("docs", node.lineno, f"Class '{node.name}' has no docstring")
        if not re.fullmatch(r"[A-Z][A-Za-z0-9]*", node.name):
            self.add("naming", node.lineno,
                     f"Class '{node.name}' should be PascalCase")
        self.generic_visit(node)

    def visit_ExceptHandler(self, node):
        if node.type is None:
            self.add("bug-risk", node.lineno,
                     "Bare 'except:' catches everything - name the exception")
        self.generic_visit(node)

    def visit_Import(self, node):
        for alias in node.names:
            if alias.name == "*":
                self.add("style", node.lineno, "Wildcard import")
        self.generic_visit(node)

    visit_ImportFrom = visit_Import


def review_code(source):
    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        return {"score": 0, "issues": [("error", e.lineno or 0,
                                        f"Syntax error: {e.msg}")],
                "lines": len(source.splitlines())}
    reviewer = Reviewer(source)
    reviewer.check_lines()
    reviewer.visit(tree)
    weights = {"error": 40, "bug-risk": 12, "complexity": 8,
               "docs": 5, "naming": 4, "style": 2}
    penalty = sum(weights.get(sev, 3) for sev, _, _ in reviewer.issues)
    return {"score": max(0, 100 - penalty),
            "issues": sorted(reviewer.issues, key=lambda x: x[1]),
            "lines": len(source.splitlines())}


def print_report(result, title="Code Review"):
    print(f"\n=== {title} ===")
    print(f"Lines: {result['lines']} | Score: {result['score']}/100")
    if not result["issues"]:
        print("No issues found - clean code!")
        return
    print(f"Issues ({len(result['issues'])}):")
    for severity, line, message in result["issues"]:
        print(f"  Line {line:<4} [{severity}] {message}")


SAMPLE_CODE = '''
import os, sys

def CalculateTotal(items, tax, discount, shipping, currency, region, extra):
    total = 0
    for item in items:
        total += item["price"] * item["quantity"]
    try:
        total = total * (1 + tax) - discount + shipping
    except:
        pass
    message = "This is a very long message string that goes well beyond the recommended line length limit for Python code style"
    print(message)
    return total

class shopping_cart:
    def add(self, item):
        self.items.append(item)
'''

GOOD_CODE = '''"""Small helper module."""


def add(a, b):
    """Return the sum of a and b."""
    return a + b
'''


def main(argv):
    if len(argv) == 2:
        try:
            with open(argv[1], encoding="utf-8") as f:
                source = f.read()
        except OSError as e:
            print(f"Error reading {argv[1]}: {e}")
            return 1
        print_report(review_code(source), f"Review of {argv[1]}")
        return 0
    print("AI Code Reviewer - Demo")
    print_report(review_code(SAMPLE_CODE), "Review of messy sample code")
    print_report(review_code(GOOD_CODE), "Review of clean sample code")
    print("\nReview your own file: python3 ai_code_reviewer.py your_file.py")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
