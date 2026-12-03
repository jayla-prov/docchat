"""Use an agent to repair code while preserving its original doctests."""

import ast
import doctest
from collections import Counter
from pathlib import Path

from tools.doctests import _run_doctests
from tools.path_utils import is_path_safe


def _doctest_examples(source):
    """Count each doctest command and its expected answer."""
    parser = doctest.DocTestParser()
    examples = Counter()
    docstring_nodes = (
        ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef
    )

    for node in ast.walk(ast.parse(source)):
        if isinstance(node, docstring_nodes):
            docstring = ast.get_docstring(node) or ""
            for example in parser.get_examples(docstring):
                examples[(example.source, example.want)] += 1

    return examples


def repair(chat, path, max_rounds=5):
    """Try to fix failing doctests while preserving the original tests."""
    if not is_path_safe(path):
        return False

    result = _run_doctests(path)
    if result.returncode == 0:
        return True
    if max_rounds <= 0:
        return False

    target = Path(path)
    try:
        original_examples = _doctest_examples(target.read_bytes())
    except (OSError, SyntaxError, ValueError):
        return False

    for _ in range(max_rounds):
        before_attempt = target.read_bytes()
        chat.send_message(
            f"Fix the code in {path} so its doctests pass. "
            "Preserve the original doctests and their expected answers.\n\n"
            f"{result.stdout}{result.stderr}"
        )

        try:
            current_examples = _doctest_examples(target.read_bytes())
        except (OSError, SyntaxError, ValueError):
            current_examples = None

        if current_examples is None or original_examples - current_examples:
            target.write_bytes(before_attempt)
            return False

        result = _run_doctests(path)
        if result.returncode == 0:
            return True

    return False