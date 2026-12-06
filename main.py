#!/usr/bin/env python3
"""Roast Your Wi-Fi, one line, no mercy.

This is the entry program for the make.fun bounty
"One Line, No Mercy: Roast Your Wi-Fi". It takes a single hard-coded
roast of the entrant's own home network, checks it against the
competition's entry rules, and drops it into ``entry.txt`` inside the
output directory so the judges can read exactly one line.

Rules enforced here (mirroring RULES.txt):
  * the entry is one line of UTF-8 text — no line breaks at all;
  * it is not empty and not whitespace only;
  * it is between 1 and 180 characters long, inclusive.

Only the Python standard library is used, and the output is fully
deterministic: every run produces the same file.
"""

import os
import sys
from pathlib import Path

CHAR_LIMIT = 180
DEFAULT_OUTPUT_DIR = "/output"
ENTRY_FILENAME = "entry.txt"

# The roast itself. Written to the brief: full bars that lie, a call
# dropped mid-sentence, and a router that only cooperates in one
# corner of the flat — capped off by comparing the network to a
# heckler in the audience.
ROAST_LINE = (
    "My Wi-Fi flashes full bars, then drops the call the second I open "
    "my mouth \u2014 it's not a network, it's a heckler that only works "
    "in one corner of the flat."
)


class EntryRejected(ValueError):
    """Raised when the roast line breaks a competition rule."""


def validate_line(line: str) -> int:
    """Check one candidate line against every entry rule.

    Returns the character count on success. Raises EntryRejected
    with a plain-language reason on the first rule that fails.
    """
    if not isinstance(line, str):
        raise EntryRejected("entry is not text")
    if not line.strip():
        raise EntryRejected("entry is empty or whitespace only")
    if "\n" in line or "\r" in line:
        raise EntryRejected("entry must fit on a single line")
    size = len(line)
    if size < 1 or size > CHAR_LIMIT:
        raise EntryRejected(
            f"entry is {size} characters, allowed range is 1-{CHAR_LIMIT}"
        )
    line.encode("utf-8")  # raises UnicodeEncodeError if not encodable
    return size


def resolve_output_dir() -> Path:
    """Pick the output directory: env override, else the default."""
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR") or DEFAULT_OUTPUT_DIR
    return Path(chosen)


def write_entry(line: str, directory: Path) -> Path:
    """Create ``directory/entry.txt`` holding ``line`` plus a newline."""
    directory.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(directory, 0o755)
    except OSError:
        # A read-only or exotic filesystem may refuse; the write
        # below will surface any real problem.
        pass
    target = directory / ENTRY_FILENAME
    target.write_text(line + "\n", encoding="utf-8", newline="\n")
    os.chmod(target, 0o644)
    return target


def run() -> int:
    try:
        char_count = validate_line(ROAST_LINE)
    except EntryRejected as problem:
        print(f"entry rejected: {problem}", file=sys.stderr)
        return 1

    destination = write_entry(ROAST_LINE, resolve_output_dir())
    print(f"wrote {destination} ({char_count} characters)")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
