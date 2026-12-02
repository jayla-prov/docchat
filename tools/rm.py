"""Delete files matching a path or glob and commit the tracked deletions"""

import glob
import os
from pathlib import Path

import git

from tools.path_utils import is_path_safe


def rm(path):
    """Delete matching files and commit their removal."""
    if not is_path_safe(path):
        return f"Error: unsafe path: {path}"

    matches = sorted({
        Path(name) for name in glob.glob(path, recursive=True)
        if Path(name).is_file() or Path(name).is_symlink()
    })
    if not matches:
        return f"No files matched: {path}"

    repo = git.Repo(".")
    root = Path(repo.working_tree_dir).resolve()

    for file in matches:
        target = file.parent.resolve() / file.name
        if not target.is_relative_to(root) or ".git" in target.relative_to(root).parts:
            return f"Error: unsafe path: {file}"

    tracked = set(repo.git.ls_files("-z").split("\0"))
    git_paths = [
        f":(literal){file.as_posix()}"
        for file in matches
        if file.as_posix() in tracked
    ]

    for file in matches:
        os.remove(file)

    if not git_paths:
        return f"Deleted {len(matches)} untracked file(s)."

    message = f"[docchat] rm {path}"
    repo.git.add("-u", "--", *git_paths)
    repo.git.commit("--only", "-m", message, "--", *git_paths)
    return f"Committed: {message}"