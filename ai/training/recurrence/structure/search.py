"""Ask whether a whole proposed passage recurs after a single exchange of X."""

from __future__ import annotations

import argparse
import mmap
from array import array
from bisect import bisect_left
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.articles.overlap import UNKNOWN, positions
from ai.training.recurrence.ledger import DATA, SOURCE
from ai.training.recurrence.structure.collect import WORK, Pattern

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

    from ai.training.recurrence.ledger import Seq


class Location(NamedTuple):
    """Number paragraphs globally and tokens within them, starting at zero."""

    paragraph: int
    start: int
    width: int


type Marks = dict[str, Location]
FIELDS = (
    "middle",
    "both",
    "whole",
    "lead",
    "short",
    "lead_short",
    "fixed",
    "lead_fixed",
    "changed",
    "same",
    "literal",
)
EMPTY = Location(-1, -1, -1)


def mark(found: Marks, name: str, loc: Location) -> None:
    """Record the first witness in corpus order for audit."""
    if name not in found or loc < found[name]:
        found[name] = loc


class Match(NamedTuple):
    """One occurrence of A and any nonempty Y on both sides in the same paragraph."""

    at: Location
    y: Seq
    lead: bool


def surround(
    table: Index, start: int, stop: int, page_starts: Sequence[int], first: int
) -> Iterator[Match]:
    """Enumerate every possible width of the repeated phrase, including widths >5."""
    text = table.text
    row = table.row(start)
    start_row = table.starts[row]
    end_row = table.starts[row + 1] - 1
    if stop > end_row:
        raise ValueError("A crosses rows")
    paragraph = first + row
    page = bisect_left(page_starts, paragraph)
    origin = page < len(page_starts) and page_starts[page] == paragraph
    # Width zero records the existence of A even if no other condition holds.
    yield Match(Location(paragraph, start - start_row, 0), (), lead=False)
    for width in range(1, min(start - start_row, end_row - stop) + 1):
        left = start - width
        if text[left] != text[stop] or text[left:start] != text[stop : stop + width]:
            continue
        loc = Location(paragraph, left - start_row, width)
        yield Match(loc, tuple(text[left:start]), origin and left == start_row)


class Query(NamedTuple):
    """Keep one query in the local numbering of the current index."""

    x: Seq
    tail: Seq
    shown: int
    found: Marks

    def examine(self, obs: Match, text: memoryview[int], left: int, right: int) -> None:
        """Check each degree of reuse, retaining the full unknown suffix of Y."""
        if not obs.y:
            mark(self.found, "middle", obs.at)
            if (
                self.shown < len(self.x)
                and left >= len(self.x)
                and tuple(text[left - len(self.x) : left]) == self.x
                and tuple(text[right : right + self.shown]) == self.x[: self.shown]
            ):
                mark(
                    self.found,
                    "literal",
                    Location(obs.at.paragraph, obs.at.start - len(self.x), len(self.x)),
                )
            return
        mark(self.found, "both", obs.at)
        stop = right + len(obs.y)
        if tuple(text[stop : stop + len(self.tail)]) != self.tail:
            return
        mark(self.found, "whole", obs.at)
        if obs.lead:
            mark(self.found, "lead", obs.at)
        if len(obs.y) <= 5:
            mark(self.found, "short", obs.at)
            if obs.lead:
                mark(self.found, "lead_short", obs.at)
        if len(obs.y) == len(self.x):
            mark(self.found, "fixed", obs.at)
            if obs.lead:
                mark(self.found, "lead_fixed", obs.at)
        if self.x == obs.y:
            mark(self.found, "same", obs.at)
            mark(self.found, "literal", obs.at)
        else:
            mark(self.found, "changed", obs.at)


def release(t: Index) -> None:
    """Avoid retaining pages of both multi-gigabyte tables in long scans."""
    if hasattr(mmap, "MADV_DONTNEED"):
        for view in (t.text, t.positions):
            region = view.obj
            if isinstance(region, mmap.mmap):
                region.madvise(mmap.MADV_DONTNEED)


def run_part(
    t: Index,
    first: int,
    page_starts: Sequence[int],
    words: list[str],
    queries: Iterable[tuple[Pattern, Marks]],
) -> None:
    """Process each literal middle once, then test all the relevant Xs and tails."""

    def local(seq: Seq) -> Seq:
        return tuple(t.ids.get(words[w], UNKNOWN) for w in seq)

    groups: dict[Seq, list[Query]] = defaultdict(list)
    for item, found in queries:
        a = local(item.middle)
        if UNKNOWN not in a:
            groups[a].append(Query(local(item.x), local(item.tail), item.shown, found))
    for n, (a, group) in enumerate(sorted(groups.items())):
        if n and n % 250 == 0:
            release(t)
        for left in positions(t, array("I", a)):
            right = left + len(a)
            for obs in surround(t, left, right, page_starts, first):
                for query in group:
                    query.examine(obs, t.text, left, right)


def patterns_for(split: str) -> list[Pattern]:
    """Read candidate routes without the reference text."""
    with (WORK / f"{split}.patterns").open(encoding="utf-8") as f:
        return [Pattern.parse(line) for line in f]


def run(split: str) -> None:
    """Search the training introductions and bodies together."""
    patterns = patterns_for(split)
    words = (SOURCE / "index" / "words").read_text(encoding="utf-8").splitlines()
    words.extend((DATA / f"{split}.new").read_text(encoding="utf-8").splitlines())
    results: list[Marks] = [{} for _ in patterns]
    training = Articles("train")
    for part in shards():
        run_part(
            Index(part.directory),
            part.first,
            training.rows,
            words,
            zip(patterns, results, strict=True),
        )
        print(
            part.name,
            [sum(field in m for m in results) for field in FIELDS],
            flush=True,
        )
    with (WORK / f"{split}.locations").open("w", encoding="utf-8") as f:
        print(*FIELDS, sep="\t", file=f)
        for found in results:
            print(
                *(" ".join(str(x) for x in found.get(key, EMPTY)) for key in FIELDS),
                sep="\t",
                file=f,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
