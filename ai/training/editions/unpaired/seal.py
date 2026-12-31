"""Record anonymous results separately from editorial controls and held-out scores."""

from __future__ import annotations

import argparse
import hashlib
from typing import TYPE_CHECKING

from ai.training.editions.unpaired.cohort import OUT, PILOT, TEST, directions
from ai.training.editions.unpaired.controls import ANONYMOUS, CONDITIONS, REFERENCE
from ai.training.editions.unpaired.write.run import OUT as LEDGERS

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


def checksum(path: Path) -> str:
    """Use sha256sum-compatible records and repository-relative paths."""
    with path.open("rb") as f:
        value = hashlib.file_digest(f, "sha256").hexdigest()
    return f"{value}  {path}"


def discovered(pairs: tuple[str, ...]) -> Iterator[Path]:
    """List every input and result of discovery, omitting all editorial joins."""
    for pair in pairs:
        folder = OUT / pair
        yield folder / "left.txt"
        yield folder / "right.txt"
        yield from (f for f in (folder / "align").iterdir() if f.is_file())
    for key in directions(pairs):
        for condition in ANONYMOUS:
            yield OUT / key / "pairs" / f"{condition}.tsv"
            yield OUT / key / "slots" / f"{condition}.ids"


def verify(direction: str) -> Path:
    """Check every request, writer input and forecast before scoring."""
    folder = LEDGERS / direction
    expected = folder / "forecasts.sha256"
    files = [OUT / direction / "requests.tsv"]
    for condition in sorted(CONDITIONS):
        files.extend(
            (
                OUT / direction / "pairs" / f"{condition}.tsv",
                folder / f"{condition}.tsv",
            )
        )
    if expected.read_text(encoding="utf-8").splitlines() != [
        checksum(f) for f in files
    ]:
        raise ValueError(f"Unrecorded or changed forecast in {direction}")
    return expected


def issued(pairs: tuple[str, ...]) -> Iterator[Path]:
    """Retain the verified writer manifests, references and prompt keys."""
    for key in directions(pairs):
        yield verify(key)
        yield OUT / key / "positions.tsv"
        yield OUT / key / "evaluation.tsv"
        for condition in REFERENCE:
            yield OUT / key / "slots" / f"{condition}.ids"


def record(stage: str, pairs: tuple[str, ...]) -> None:
    """Produce a checked artifact list on standard output."""
    files = discovered(pairs) if stage == "discovered" else issued(pairs)
    for path in sorted(files, key=str):
        print(checksum(path))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("discovered", "issued"))
    parser.add_argument("scope", choices=("pilot", "test"))
    args = parser.parse_args()
    record(args.stage, PILOT if args.scope == "pilot" else TEST)
