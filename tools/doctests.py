"""run verbose doctests and return their report."""

import subprocess
import sys

from tools.path_utils import is_path_safe


def doctests(path):
    """Run verbose doctests for a safe relative path."""
    if not is_path_safe(path):
        return f"Error: unsafe path: {path}"

    result = subprocess.run(
        [sys.executable, "-m", "doctest", "--verbose", path],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout + result.stderr