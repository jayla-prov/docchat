"""Write a batch of files and commit the changes."""

from pathlib import Path

import git

from tools.doctests import doctests
from tools.path_utils import is_path_safe


def write_files(files, commit_message):
    """Write UTF-8 files, commit the batch, and report Python doctests."""
    if not files:
        return "No files to write."

    paths = [entry["path"] for entry in files]
    for path in paths:
        if not is_path_safe(path):
            return f"Error: unsafe path: {path}"

    repo = git.Repo(".")
    for entry in files:
        target = Path(entry["path"])
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(entry["contents"], encoding="utf-8")

    git_paths = [f":(literal){path}" for path in paths]
    repo.git.add("--", *git_paths)

    message = "No file changes to commit."
    if repo.git.diff("--cached", "--name-only", "--", *git_paths):
        repo.git.commit("--only", "-m", f"[docchat] {commit_message}", "--", *git_paths)
        message = f"Committed: [docchat] {commit_message}"

    reports = [message]
    for path in paths:
        if path.endswith(".py"):
            reports.append(f"{path}\n{doctests(path)}")

    return "\n".join(reports)