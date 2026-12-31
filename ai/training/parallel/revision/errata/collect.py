"""Compare pairs of quoted words with the rest of a book."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.pg19 import DEST

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row

OUT = DEST.parent / "parallel" / "revision" / "errata"
MARKS = frozenset(('"', "'", "“", "”"))
LIMIT = 14_300


class Mention(NamedTuple):
    """Two quoted words in one paragraph, with signed positions intact."""

    book: str
    row: int
    cut: int
    x: str
    y: str
    seen: int
    bridge: Row

    def line(self) -> str:
        """Serialize one occurrence, separating the last field into words."""
        return "\t".join([*map(str, self[:-1]), " ".join(self.bridge)])


def records(*, learning: bool) -> list[str]:
    """Split PG-19's training books in their original prepared order."""
    with (DEST / "books.tsv").open(encoding="utf-8") as f:
        ids = [line.split()[1] for line in f if line.startswith("train\t")]
    if len(ids) != 2 * LIMIT:
        raise ValueError("The split requires exactly 28,600 training books")
    return ids[:LIMIT] if learning else ids[LIMIT:]


def notes(lines: list[bytes]) -> set[int]:
    """Find blocks beginning in the margins of this edition."""
    selected: set[int] = set()
    for i in [
        *range(min(len(lines), 75)),
        *range(max(75, len(lines) - 75), len(lines)),
    ]:
        line = lines[i].lower()
        if b"transcrib" in line or b"errata" in line:
            selected.update(range(i, min(i + 75, len(lines))))
    return selected


def quoted(words: Row) -> Iterator[tuple[int, str, str, Row]]:
    """Keep the next quoted single word with an intervening Collection."""
    for i in range(len(words) - 6):
        if words[i] not in MARKS or words[i + 2] not in MARKS:
            continue
        x = words[i + 1]
        if not x.isalpha() or words[i + 3] in MARKS:
            continue
        for j in range(i + 4, min(i + 10, len(words) - 2)):
            if words[j] not in MARKS:
                continue
            y = words[j + 1]
            if words[j + 2] in MARKS and y.isalpha() and x != y:
                yield i, x, y, words[i + 3 : j]
            break


def study(book: str, lines: list[bytes]) -> tuple[int, list[Mention]]:
    """Label each pair only by actual occurrences outside the note blocks."""
    selected = notes(lines)
    pairs = [
        (i, j, x, y, gap)
        for i in sorted(selected)
        for j, x, y, gap in quoted(tuple(lines[i].decode().split()))
    ]
    if not pairs:
        return len(selected), []
    seen: set[bytes] = set()
    for i, line in enumerate(lines):
        if i not in selected:
            seen.update(line.split())
    return len(selected), [
        Mention(book, i, j, x, y, (x.encode() in seen) + 2 * (y.encode() in seen), gap)
        for i, j, x, y, gap in pairs
    ]


def discover(book: str) -> tuple[int, list[Mention]]:
    """Keep one book entirely on one side of the split."""
    return study(book, (DEST / "parts" / book).read_bytes().splitlines())


def save(part: str) -> None:
    """Write compact observations without copying passages into the repository."""
    ids = records(learning=part == "learn")
    OUT.mkdir(parents=True, exist_ok=True)
    count: Counter[str] = Counter()
    with (OUT / f"{part}.tsv").open("w", encoding="utf-8") as output:
        for n, items in map(discover, ids):
            count["books"] += 1
            count["blocks present"] += bool(n)
            count["rows in blocks"] += n
            count["books with pairs"] += bool(items)
            count["books with one-sided pairs"] += any(r.seen in {1, 2} for r in items)
            for row in items:
                print(row.line(), file=output)
                count[f"seen {row.seen}"] += 1
    print(part, dict(count))


def read(part: str) -> Iterator[Mention]:
    """Load the entries with the original spelling and case."""
    with (OUT / f"{part}.tsv").open(encoding="utf-8") as f:
        for line in f:
            book, row, i, x, y, seen, gap = line.rstrip("\n").split("\t")
            yield Mention(book, int(row), int(i), x, y, int(seen), tuple(gap.split()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("learn", "check"))
    args = parser.parse_args()
    save(args.part)
