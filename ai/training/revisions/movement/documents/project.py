"""Follow two neighboring paragraphs as two Collections in a longer sequence."""

from __future__ import annotations

from itertools import groupby, pairwise
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path
    from typing import BinaryIO


class Ends(NamedTuple):
    """Keep only visible boundary Masses and old coordinates in the current page."""

    old: int
    new: int
    visible: bytes


def ends(text: bytes) -> bytes:
    """Two tokens at either end, with spelling and punctuation untouched."""
    a, b, _ = text.split(b" ", 2)
    _, y, z = text.rsplit(b" ", 2)
    return a + b" " + b + b"\t" + y + b" " + z


def geometry(i: int, n: int, x: int, y: int) -> int:
    """Mark the two ends of the retained sequence and true source adjacency."""
    if not 0 <= i < n - 1 or x >= y:
        raise ValueError("Invalid paragraph positions")
    return int(x + 1 == y) + 2 * int(i == 0) + 4 * int(i + 2 == n)


def emit(page: bytes, rows: list[Ends], out: BinaryIO) -> int:
    """Report only actually reversed adjacencies for training."""
    if len(rows) < 2:
        return 0
    order = sorted(r.new for r in rows)
    ranks = {row: i for i, row in enumerate(order)}
    if len(ranks) != len(rows):
        raise ValueError("Shared destination")
    n = 0
    for i, (x, y) in enumerate(pairwise(rows)):
        if ranks[x.new] != ranks[y.new] + 1:
            continue
        mask = geometry(i, len(rows), x.old, y.old)
        out.write(b"\t".join((page, str(mask).encode(), x.visible, y.visible)) + b"\n")
        n += 1
    return n


def train(source: Path, visible: Path, moves: Path) -> None:
    """Project a single sequential read onto short visible columns and observed moves."""
    current = b""
    rows: list[Ends] = []
    count = 0
    with source.open("rb") as f, visible.open("wb") as old, moves.open("wb") as out:
        for line in f:
            page, _, i, j, span, _ = line.split(b"\t")
            profile = ends(span)
            old.write(b"\t".join((page, i, profile)) + b"\n")
            if current != page:
                count += emit(current, rows, out)
                current = page
                rows = []
            rows.append(Ends(int(i), int(j), profile))
        count += emit(current, rows, out)
    print(count, "observed reversed adjacencies", flush=True)


def expose(source: Path, visible: Path) -> None:
    """Pass only page grouping, earlier order and earlier spelling to the writer."""
    with source.open("rb") as f, visible.open("wb") as out:
        for line in f:
            page, _, i, _, old, _ = line.split(b"\t")
            out.write(b"\t".join((page, i, ends(old))) + b"\n")


type Cells = tuple[str, ...]


def cells(head: str, tail: str) -> Cells:
    """Describe positions +1 and +2 from Start, -1 and -2 from End."""
    return (head.partition(" ")[0], tail.rpartition(" ")[-1], head, tail)


class Placement(NamedTuple):
    """Observe one candidate at its old page position."""

    i: int
    mask: int
    columns: Cells


def group(lines: Iterable[str]) -> Iterator[tuple[int, list[tuple[int, Cells]]]]:
    """Keep page identities outside the descriptive columns."""
    for page, items in groupby(lines, key=lambda s: s.partition("\t")[0]):
        row = []
        for text in items:
            _, i, before, after = text.rstrip("\n").split("\t")
            row.append((int(i), cells(before, after)))
        yield int(page), row


def sites(rows: list[tuple[int, Cells]]) -> Iterator[Placement]:
    """Make exactly one candidate per boundary between two retained paragraphs."""
    for i, ((x, a), (y, b)) in enumerate(pairwise(rows)):
        yield Placement(i, geometry(i, len(rows), x, y), (*a, *b, ""))
