"""Compare the recovered ternary columns with the original observations."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING
from zipfile import ZipFile

from ai.inference.experiments.functional.empirical.recover import decode

if TYPE_CHECKING:
    from ai.inference.experiments.functional.empirical.recover import Table


def columns(rows: Table) -> Table:
    """Ignore sign and ordering while preserving multiplicity."""
    return sorted(max(col, tuple(-x for x in col)) for col in zip(*rows, strict=True))


if __name__ == "__main__":
    recovered = decode(Path(sys.argv[1]).read_bytes())
    with ZipFile(sys.argv[2]) as source:
        records = source.read("house-votes-84.data").splitlines()
    mapping = {b"y": 1, b"n": -1, b"?": 0}
    original = [tuple(mapping[x] for x in line.split(b",")[1:]) for line in records]
    if columns(original) != columns(recovered):
        raise ValueError("The known and inferred columns differ.")
    print("All columns match up to order and sign.")
