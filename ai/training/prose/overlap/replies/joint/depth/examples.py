"""Trace the first new positional distinctions between actual next-Mass choices."""

from __future__ import annotations

import argparse
import mmap
from bisect import bisect_right
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.prose.overlap.replies.joint.depth.matched import width
from ai.training.prose.overlap.replies.joint.depth.report import (
    ALL,
    SHAPES,
    Author,
    observations,
)
from ai.training.prose.overlap.replies.joint.depth.run import (
    EARLIER,
    SOURCES,
    WITNESS,
    WRITERS,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.overlap.replies.joint.depth.report import Evidence


class Trace(NamedTuple):
    """One strictly preferred candidate and one of the distinguishing witnesses."""

    index: int
    comparison: Evidence
    word: int
    position: int
    size: int
    shape: int
    prefer_issued: bool

    def selected(self) -> int:
        """Return the ID of the proposal with the larger count."""
        q = self.comparison.choice
        return q.issued if self.prefer_issued else q.rival


def first_change(e: Evidence) -> tuple[int, int, bool] | None:
    """Find the first unequal size, then the first extra pattern at that size."""
    for size in (3, 4, 5):
        a, b = ALL[size] & e.issued, ALL[size] & e.rival
        if a.bit_count() != b.bit_count():
            own = a.bit_count() > b.bit_count()
            different = (a & ~b) if own else (b & ~a)
            return size, (different & -different).bit_length() - 1, own
    return None


def selection(split: str, path: Path) -> Iterator[Trace]:
    """Keep first lexical success and error at each depth for each combined rival."""
    data = Author(ROOT / "prose", split, path)
    seen: set[tuple[int, int, bool]] = set()
    for index, e in enumerate(observations(path)):
        q = e.choice
        if q.writer < len(EARLIER) or not width(e):
            continue
        result = first_change(e)
        if result is None:
            continue
        actual = data.read(q)
        if not actual.lexical or actual.word not in {q.issued, q.rival}:
            continue
        size, shape, own = result
        key = q.writer, size, own == (actual.word == q.issued)
        if key in seen:
            continue
        seen.add(key)
        row = bisect_right(data.first, q.request) - 1
        yield Trace(index, e, actual.word, row, size, shape, own)


def print_example(item: Trace, split: Paragraphs, names: dict[int, str]) -> None:
    """Identify the actual prompt and the two words, retaining article provenance."""
    e = item.comparison
    q = e.choice
    page = split.by_row(item.position)
    print(
        WRITERS[q.writer],
        SOURCES[q.source],
        q.request,
        "size",
        item.size,
        "success",
        int(item.selected() == item.word),
    )
    print(page.title, page.url, page.revision_url)
    print(
        *(names[x] for x in q.left),
        "|",
        names[item.word],
        "issued",
        names[q.issued],
        "rival",
        names[q.rival],
    )
    print("width", width(e), "preferred", names[item.selected()])
    print(
        "scores",
        *(
            f"{(e.issued & ALL[k]).bit_count()}/{(e.rival & ALL[k]).bit_count()}"
            for k in range(2, 7)
        ),
    )


def example_witness(
    item: Trace,
    training: Paragraphs,
    starts: memoryview[int],
    path: Path,
    names: dict[int, str],
) -> None:
    """Trace a supporting site with unrestricted intervening words."""
    with (path / "witnesses").open("rb") as stream:
        row = 2 * item.index + int(not item.prefer_issued)
        stream.seek(WITNESS.size * row)
        pos = int(WITNESS.unpack(stream.read(WITNESS.size))[item.shape])
    index = bisect_right(starts, pos) - 1
    places: tuple[int, ...] = SHAPES[item.shape]
    page = training.by_row(index)
    text = training.text(index).casefold().split()
    offset = pos - starts[index] - places[0]
    values: tuple[int, ...] = (*item.comparison.choice.left, item.selected())
    if not pos or any(names[values[i]] != text[offset + i] for i in places):
        raise ValueError("Misaligned witness")
    print("offsets", *(i - 5 for i in places), "site", pos)
    print(page.title, page.url, page.revision_url)
    print(*text[offset + places[0] : offset + 6])


def examples(split: str) -> None:
    """Use only sampled prompts with equal contiguous and signed-pair evidence."""
    path = ROOT / "prose" / "overlap" / "replies" / "joint" / "depth" / split
    chosen = list(selection(split, path))
    wanted = {x for item in chosen for x in item.comparison.choice.left}
    for item in chosen:
        wanted.update((item.comparison.choice.issued, item.comparison.choice.rival))
    training = ROOT / "links" / "index"
    with (training / "words").open(encoding="utf-8") as f:
        names = {i: word.rstrip("\n") for i, word in enumerate(f) if i in wanted}
    with (
        Paragraphs(split) as prompts,
        Paragraphs("train") as source,
        (training / "starts").open("rb") as fh,
        mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as offsets,
        memoryview(offsets).cast("I") as starts,
    ):
        for ex in chosen:
            print_example(ex, prompts, names)
            example_witness(ex, source, starts, path, names)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    examples(args.split)
