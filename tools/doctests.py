"""Run verbose doctests and return their report."""

import os
import subprocess
import sys
from tempfile import TemporaryDirectory

from tools.path_utils import is_path_safe


def _run_doctests(path):
    """Run the doctest command against the current source."""
    with TemporaryDirectory() as cache:
        env = os.environ.copy()
        env["PYTHONPYCACHEPREFIX"] = cache
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        return subprocess.run(
            [sys.executable, "-m", "doctest", "--verbose", path],
            capture_output=True,
            text=True,
            check=False,
            env=env,
        )


def doctests(path):
    """Run verbose doctests for a safe relative path."""
    if not is_path_safe(path):
        return f"Error: unsafe path: {path}"

    result = _run_doctests(path)
    return result.stdout + result.stderr