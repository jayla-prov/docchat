"""write and commit one file"""

from tools.write_files import write_files


def write_file(path, contents, commit_message):
    """Write one UTF-8 file and report its doctests if it is Python."""
    return write_files([{"path": path, "contents": contents}], commit_message)