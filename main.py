#!/usr/bin/env python3
"""Write one loading-screen tip for surviving everyday adult life.

The whole entry is a single sentence. Keeping the text in one constant
makes the output deterministic: every run writes exactly the same line,
with no randomness, no network access, and no third-party packages.
"""

import os
import stat
import tempfile
from pathlib import Path

# Gate limits from the competition rules: 1-160 characters, and the task
# brief asks for a single sentence of at most 25 words.
MAX_CHARACTERS = 160
MAX_WORDS = 25

TIP = (
    "Tip: Put the birthday card in your car now, or you'll be signing it "
    "on the steering wheel outside like a raccoon with a deadline."
)


def check_tip(text: str) -> None:
    """Fail loudly rather than emit an entry the gate would reject."""
    if not text or text != text.strip():
        raise ValueError("tip must be non-empty with no surrounding space")
    if "\n" in text or "\r" in text:
        raise ValueError("tip must be a single line")
    if len(text) > MAX_CHARACTERS:
        raise ValueError(f"tip is {len(text)} characters, limit is {MAX_CHARACTERS}")
    if len(text.split()) > MAX_WORDS:
        raise ValueError(f"tip is {len(text.split())} words, limit is {MAX_WORDS}")
    if not text.endswith(".") or text.count(".") != 1:
        raise ValueError("tip must be exactly one complete sentence")


def output_path() -> Path:
    """Resolve the entry file, honouring the grader's override variable."""
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return Path(directory) / "entry.txt"


def write_entry(destination: Path, text: str) -> None:
    """Write atomically, then make the result readable by any user.

    The temporary file lives in the destination directory so os.replace
    is a same-filesystem rename. mkstemp creates it mode 0600, so an
    explicit chmod to 0644 after the rename is essential: the grader
    may read the file as a different user than the one running this.
    """
    destination.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary_name = tempfile.mkstemp(
        dir=destination.parent, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(text + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary_name, destination)
    except BaseException:
        # Never leave a half-written temp file behind on failure.
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise
    os.chmod(destination, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)


def main() -> None:
    check_tip(TIP)
    write_entry(output_path(), TIP)


if __name__ == "__main__":
    main()
