"""Apply a recurrent layout to every pair, including unfamiliar spellings."""

from __future__ import annotations

import argparse
import subprocess
from array import array
from typing import TYPE_CHECKING

from ai.training.alternates.common import ARTICLES, DATA, compile_scan
from ai.training.alternates.layout.observe import FOLDER, select
from ai.training.alternates.terms import registry

if TYPE_CHECKING:
    from pathlib import Path


def transfer(source: Path, root: Path, folder: Path) -> None:
    """Find literal and case-insensitive equalities separately from the layout."""
    layout = select(folder)
    forms = registry(root)
    with (root / "spelling").open(encoding="ascii") as f:
        singles = {
            term.text.casefold(): int(line.split()[0])
            for term, line in zip(forms, f, strict=True)
            if " " not in term.text
        }
    reduced = array("I")
    for term in forms:
        words = term.text.split()
        short = "".join(word[0] for word in words).casefold()
        reduced.append(singles.get(short, 0) if len(words) > 1 else 0)
    with (folder / "initials").open("wb") as out:
        reduced.tofile(out)
    subprocess.run(
        [
            compile_scan("layout/transfer", root),
            source,
            root,
            folder,
            str(layout.gap),
            str(layout.before),
            str(layout.after),
        ],
        check=True,
    )


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    transfer(ARTICLES, DATA, FOLDER)
