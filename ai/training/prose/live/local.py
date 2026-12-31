"""Make the position experiments available on ordinary local text files."""

from __future__ import annotations

import subprocess
import sys
from contextlib import redirect_stdout
from typing import TYPE_CHECKING

from ai.training.completion.index import build
from ai.training.corpus.encyclopedia import tokenize
from ai.training.prose import prepare
from ai.training.prose.run import compile_program

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path


def local(files: Sequence[Path], base: Path) -> None:
    """Treat each file as one document and each nonempty line as one row."""
    folder = base / "links"
    folder.mkdir()
    (folder / "files").touch()
    total = 0
    with (
        (folder / "train.txt").open("w", encoding="utf-8") as text,
        (folder / "train.ids").open("w", encoding="ascii") as ids,
        (folder / "train.pages").open("w", encoding="ascii") as meta,
    ):
        for i, path in enumerate(files, 1):
            start = total
            with path.open(encoding="utf-8") as source:
                for line in source:
                    if row := tokenize(line):
                        print(row, file=text)
                        print(i, file=ids)
                        total += 1
            print(i, 0, 0, i, start, total, "-", "-", sep="\t", file=meta)
    if not total:
        raise ValueError("Empty training collection")
    # Same code used on the small Wikipedia rehearsal.
    with redirect_stdout(sys.stderr):
        build(folder / "train.txt", folder / "index")
    prepare.build("train", folder, base / "prose")
    print(
        subprocess.check_output(
            [compile_program("returns/previous", base), base], text=True
        ),
        end="",
        file=sys.stderr,
    )
