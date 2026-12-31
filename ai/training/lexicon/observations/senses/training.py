"""Build identical signed columns for every alphabetic PG-19 Mass."""

from __future__ import annotations

import subprocess
from array import array
from typing import TYPE_CHECKING

from ai.training.lexicon.observations.senses.screen import (
    INDEX,
    WORK,
    build,
    ids,
    ledger,
)

if TYPE_CHECKING:
    from pathlib import Path

TRAIN = WORK / "train"


def columns() -> None:
    """Scan PG-19 only. The vocabulary is independent of every evaluation."""
    TRAIN.mkdir(parents=True, exist_ok=True)
    ledger(TRAIN)
    ids(set(), alphabet=TRAIN / "alpha.bin")
    subprocess.run([build(TRAIN, "table"), TRAIN, INDEX / "text"], check=True)


def numbers(path: Path, dtype: str = "I") -> array[int]:
    """Read an array of native unsigned counters."""
    values: array[int] = array(dtype)
    values.frombytes(path.read_bytes())
    return values


if __name__ == "__main__":
    columns()
