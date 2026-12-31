"""Record two rows per article using a shared vocabulary and separate boundaries."""

from __future__ import annotations

import argparse
from array import array
from itertools import islice
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from typing import BinaryIO

DATA = Path("tmp/symbols/descriptions")
HERE = Path(__file__).parent
PILOT = 75_000
BATCH = 2**20


def root(*, pilot: bool) -> Path:
    """Keep the rehearsal and full preparation completely separate."""
    base = DATA / "write"
    return base / "pilot" if pilot else base


def pair_rows(
    a: Iterable[str], b: Iterable[str], limit: int | None
) -> Iterator[tuple[str, str]]:
    """When a row is missing, keep its two boundaries with no positions."""
    for text, short in islice(zip(a, b, strict=True), limit):
        if text.strip() and short.strip():
            yield text, short
        else:
            yield "", ""


class Rows:
    """Append case-folded position IDs. Keep each spelling available for traces."""

    out: BinaryIO

    def __init__(self, folder: Path, words: dict[str, int]) -> None:
        """Empty Mass at zero represents the end of the row."""
        folder.mkdir()
        self.words = words
        self.folder = folder
        self.out = (folder / "text").open("wb")
        self.start: array[int] = array("I")
        self.tokens: array[int] = array("I", [0, 0])
        if self.tokens.itemsize != 4:
            raise ValueError("Expected 32-bit integers")
        self.count = 0

    def append(self, line: str) -> None:
        """Assign IDs to unseen words by their first observation over the two kinds of rows."""
        self.start.append(self.count + len(self.tokens))
        for word in line.casefold().split():
            self.tokens.append(self.words.setdefault(word, len(self.words)))
        self.tokens.append(0)
        if len(self.tokens) >= BATCH:
            self.flush()

    def flush(self) -> None:
        """Leave most positions on disk while an index is being built."""
        self.tokens.tofile(self.out)
        self.count += len(self.tokens)
        self.tokens = array("I")

    def close(self) -> None:
        """Include a final position pointing just past the last End."""
        self.flush()
        self.out.close()
        self.start.append(self.count)
        with (self.folder / "starts").open("wb") as f:
            self.start.tofile(f)


def encode(folder: Path, rows: Iterable[tuple[str, str]]) -> None:
    """Consume training only. No vocabulary items come from new pages."""
    words = {"": 0}
    source = Rows(folder / "source", words)
    short = Rows(folder / "short", words)
    used = n = 0
    try:
        for n, (a, b) in enumerate(rows, 1):
            source.append(a)
            short.append(b)
            used += bool(a)
            if not n % 1_000_000:
                print(n, len(words), flush=True)
    finally:
        source.close()
        short.close()
    with (folder / "words").open("w", encoding="utf-8") as f:
        for word in words:
            f.write(word + "\n")
    print(f"{n} pages with {used} nonempty pairs. {len(words) - 1} distinct Masses.")
    print(
        source.count - 2 - n,
        "prose tokens,",
        short.count - 2 - n,
        "description tokens.",
    )


def create(*, pilot: bool, training_folder: Path = DATA) -> None:
    """Complete both files before the index becomes visible to readers."""
    base = root(pilot=pilot)
    base.mkdir(exist_ok=True, parents=True)
    if (base / "index").exists():
        raise FileExistsError(f"{base}/index exists")
    with (
        TemporaryDirectory(dir=base) as temp,
        (training_folder / "train.first.txt").open(encoding="utf-8") as a,
        (training_folder / "train.clean.txt").open(encoding="utf-8") as b,
    ):
        work = Path(temp) / "index"
        work.mkdir()
        encode(work, pair_rows(a, b, PILOT if pilot else None))
        work.replace(base / "index")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    create(pilot=args.pilot)
