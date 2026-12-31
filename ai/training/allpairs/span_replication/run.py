"""Repeat the Brown placement protocol independently in WikiText articles."""

from __future__ import annotations

import argparse
import json
import mmap
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import groupby, islice
from operator import itemgetter
from pathlib import Path
from typing import TYPE_CHECKING, overload, override

from ai.training.allpairs.collections.run import Index, Node, summarize

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from ai.training.allpairs.collections.run import Span

WIKI = Path("tmp/symbols/wiki")
WORK = Path("tmp/symbols/allpairs/span_replication")
RESERVE = 1000
SCALES = ("small", "medium", "large")


def integers(path: Path) -> memoryview[int]:
    """Read native unsigned integers from the shared completion index or order."""
    with path.open("rb") as stream:
        return memoryview(mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ)).cast(
            "I"
        )


def boundaries() -> dict[str, tuple[int, int, int]]:
    """Find exclusive document, row, and text cutoffs after whole articles."""
    starts = integers(WIKI / "index/starts")
    with (WIKI / "train.ids").open(encoding="utf8") as stream:
        sizes = [sum(1 for _ in group) for _, group in groupby(stream)]
    result: dict[str, tuple[int, int, int]] = {}
    row = 0
    for i, size in enumerate(sizes[:-RESERVE], 1):
        row += size
        for name, amount in (("small", 1_000_000), ("medium", 10_000_000)):
            if name not in result and starts[row] - row - 2 >= amount:
                result[name] = (i, row, starts[row])
    result["large"] = len(sizes) - RESERVE, row, starts[row]
    return result


class Nodes(dict[tuple[str, ...], Node]):  # ruff: ignore[subclass-builtin]
    """Supply the Brown scorer's node lookups only where it requests them."""

    def __init__(self, resolve: Callable[[Span], Node | None]) -> None:
        """Bind the lookup for one scale."""
        super().__init__()
        self.resolve = resolve

    @overload
    def get(self, key: Span, default: None = None, /) -> Node | None: ...
    @overload
    def get(self, key: Span, default: Node, /) -> Node: ...
    @overload
    def get[T](self, key: Span, default: T, /) -> Node | T: ...
    @override
    def get[T](self, key: Span, default: T | None = None, /) -> Node | T | None:
        """Return the same node as in the eager table, or the default."""
        return self.resolve(key) or default


class Lookup(Index):
    """Search complete row suffixes via prefix intervals and resolve all cuts."""

    def __init__(self, directory: Path, order: Path) -> None:
        """Only count and node.get are needed by the original comparator."""
        super().__init__([])
        self.text = integers(directory / "text")
        self.starts = integers(directory / "starts")
        self.order = integers(order)
        self.ids = {
            word: i
            for i, word in enumerate(
                (directory / "words").read_text(encoding="utf8").splitlines()
            )
        }
        self.bounds = lru_cache(maxsize=200000)(self.interval)
        self.lookup = lru_cache(maxsize=200000)(self.resolve)
        self.nodes = Nodes(self.lookup)

    def interval(self, span: Span) -> tuple[int, int]:
        """Within each matching prefix the next token codes are sorted."""
        if not span:
            return 0, len(self.order)
        target = self.ids.get(span[-1])
        if not target:
            return 0, 0
        lo, hi = self.bounds(span[:-1])
        order, text = self.order, self.text
        width = len(span) - 1

        def following(i: int) -> int:
            return text[order[i] + width]

        values = range(hi)
        left = bisect_left(values, target, lo, hi, key=following)
        right = bisect_right(values, target, left, hi, key=following)
        return left, right

    @override
    def count(self, span: Span) -> int:
        """Count witnesses in the training prefix only."""
        lo, hi = self.bounds(span)
        return hi - lo

    @override
    def occurrences(self, span: Span) -> Iterator[tuple[int, int, int]]:
        """Recover source row and half-open token offsets for each match."""
        lo, hi = self.bounds(span)
        for position in self.order[lo:hi]:
            row = bisect_right(self.starts, position) - 1
            start = position - self.starts[row]
            yield row, start, start + len(span)

    def resolve(self, span: Span) -> Node | None:
        """Query diversity at both boundaries and recurse on every cut."""
        lo, hi = self.bounds(span)
        width = len(span)
        if lo == hi:
            return None
        if width == 1:
            return Node(lo, hi, diverse=True, cuts=(0,))
        if hi - lo < 2:
            return None
        text, order = self.text, self.order
        left = text[order[lo] - 1]
        diverse = text[order[lo] + width] != text[order[hi - 1] + width] and any(
            text[order[i] - 1] != left for i in range(lo + 1, hi)
        )
        cuts = tuple(
            i
            for i in range(1, width)
            if diverse and self.passes(span[:i]) and self.passes(span[i:])
        )
        return Node(lo, hi, diverse, cuts)

    def passes(self, span: Span) -> bool:
        """Check child existence guaranteed by parent recurrence."""
        node = self.lookup(span)
        if node is None:
            raise ValueError("Missing recurrent child")
        return node.passes


def articles(split: str, start: int) -> Iterator[tuple[str, list[Span]]]:
    """Read the held-out suffix of train or the named official split."""
    with (
        (WIKI / f"{split}.txt").open(encoding="utf8") as rows,
        (WIKI / f"{split}.ids").open(encoding="utf8") as ids,
    ):
        data = islice(zip(ids, rows, strict=True), start, None)
        for doc, group in groupby(data, key=itemgetter(0)):
            yield doc.strip(), [tuple(line.casefold().split()) for _, line in group]


def audit() -> dict[str, int]:
    """Count reused paragraphs per reserved article, including repeats."""
    _, offset, _ = boundaries()["large"]
    owners: dict[str, list[str]] = defaultdict(list)
    with (
        (WIKI / "train.ids").open(encoding="utf8") as ids,
        (WIKI / "train.txt").open(encoding="utf8") as rows,
    ):
        for doc, line in islice(zip(ids, rows, strict=True), offset, None):
            owners[line.casefold()].append(doc.strip())
    found: Counter[str] = Counter()
    with (WIKI / "train.txt").open(encoding="utf8") as rows:
        for line in islice(rows, offset):
            found.update(owners.pop(line.casefold(), []))
    return dict(found)


def main() -> None:
    """Output one JSON record per article and condition for a single scale."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scale", choices=(*SCALES, "bounds", "audit"))
    parser.add_argument(
        "split", choices=("dev", "test", "train", "screened"), nargs="?", default="dev"
    )
    args = parser.parse_args()
    if args.scale == "audit":
        reused = audit()
        print(len(reused), "articles", sum(reused.values()), "paragraphs")
        return
    limits = boundaries()
    if args.scale == "bounds":
        print(limits)
        return
    _, rows, end = limits[args.scale]
    index = Lookup(WIKI / "index", WORK / args.scale)
    if len(index.order) != end - rows - 2:
        raise ValueError("Unexpected number of sorted token positions")
    excluded = set(audit()) if args.split == "screened" else set()
    split = "train" if excluded else args.split
    start = limits["large"][1] if split == "train" else 0
    for doc, body in articles(split, start):
        if doc in excluded:
            continue
        for hard in (False, True):
            print(
                json.dumps(
                    (
                        doc,
                        "matched" if hard else "random",
                        summarize(index, body, hard=hard),
                    )
                ),
                flush=True,
            )


if __name__ == "__main__":
    main()
