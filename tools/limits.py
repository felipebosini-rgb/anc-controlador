"""Count physical lines, including comments and blanks inside each definition."""

import ast
import sys
from pathlib import Path

import lizard


def spans(path, source):
    if path.suffix == ".py":
        for node in ast.walk(ast.parse(source, filename=str(path))):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                start = min([node.lineno] + [d.lineno for d in node.decorator_list])
                yield node.name, node.end_lineno - start + 1
    else:
        for func in lizard.analyze_file(str(path)).function_list:
            yield func.name, func.end_line - func.start_line + 1


def violations(path):
    source = path.read_text(encoding="utf-8")
    count = len(source.splitlines())
    if count > 400:
        yield f"{path}: {count} linhas (máximo 400)"
    for name, size in spans(path, source):
        if size > 60:
            yield f"{path} / {name}: {size} linhas (máximo 60)"


if __name__ == "__main__":
    errors = [error for arg in sys.argv[1:] for error in violations(Path(arg))]
    if errors:
        sys.exit("\n".join(errors))
