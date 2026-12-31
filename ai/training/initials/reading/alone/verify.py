"""Validate responses to a single isolated packet of openings."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import NamedTuple


class Choice(NamedTuple):
    """Use zero and a hyphen for a missing name and optional spelling respectively."""

    start: int
    spelling: str


def parse(text: str, votes: str) -> list[Choice]:
    """Check all bracket positions, line identifiers and optional spellings."""
    out = []
    for line, response in zip(text.splitlines(), votes.splitlines(), strict=True):
        n, hint = line.split("\t")
        i, number, word = response.split("\t")
        pos = int(number)
        if i != n or not 0 <= pos < len(hint.split()):
            raise ValueError(f"Check position or row at {n}")
        if word != "-" and not (
            pos > 0
            and word.isascii()
            and word.isalpha()
            and word.isupper()
            and 2 <= len(word) <= 7
        ):
            raise ValueError(f"Check spelling at {n}")
        out.append(Choice(pos, word))
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    path = parser.parse_args().packet
    results = parse(
        path.read_text(encoding="utf-8"),
        path.with_suffix(".ratings").read_text(encoding="utf-8"),
    )
    print("valid", len(results))
