"""Find prompts in which a previous paragraph could supply a new occurrence."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.corpus.articles.lookup import Articles
from ai.training.parallel.align import anchors

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Positions, Row

OUT = ROOT / "parallel-articles"
MAX_PREFIX = 64
SUFFIX = 3
LIMIT = 6
HISTORY = 16
END = "<paragraph-end>"


class Prompt(NamedTuple):
    """A record of visible symbols with zero-based global paragraph numbers."""

    page: str
    row: int
    start: Row
    previous: int
    old: Row
    tail: Row

    def key(self) -> tuple[int, int]:
        """Identify openings by paragraph and visible token count."""
        return self.row, len(self.start)

    def show(self) -> str:
        """Preserve the display form including case and punctuation."""
        return json.dumps(self, ensure_ascii=False, separators=(",", ":"))

    @classmethod
    def read(cls, line: str) -> Prompt:
        """Restore a display without accessing any author continuation."""
        page, r, start, p, old, tail = json.loads(line)
        return cls(page, r, tuple(start), p, tuple(old), tuple(tail))


def prompts(split: str) -> Iterator[Prompt]:
    """Read the selected prefix and exact old paragraph for each request."""
    with (OUT / f"{split}.requests").open(encoding="utf-8") as f:
        for line in f:
            yield Prompt.read(line)


def aligned(old: Row, start: Row) -> Positions:
    """Match identical tokens in order, forcing the final three positions."""
    if len(old) < SUFFIX or len(start) < SUFFIX or old[-SUFFIX:] != start[-SUFFIX:]:
        raise ValueError("Incompatible rows")
    return anchors(old[:-SUFFIX], start[:-SUFFIX]) + tuple(
        (len(old) + i, len(start) + i) for i in range(-SUFFIX, 0)
    )


type Rank = tuple[Fraction, int, int, int, int]


def match(start: Row, old: Row, tail: Row, number: int) -> Rank | None:
    """Require repetition in the earlier text and similar visible position sets."""
    if not any(
        x.isalpha() and x not in start and x in old[:-SUFFIX] for x in tail[:LIMIT]
    ):
        return None
    upper = (Counter(old) & Counter(start)).total()
    size = max(len(old), len(start))
    if upper < 5 or 2 * upper < size:
        return None
    agreement = len(aligned(old, start))
    if agreement < 5 or 2 * agreement < size:
        return None
    signed = sum(x == y for x, y in zip(reversed(start), reversed(old), strict=False))
    return Fraction(agreement, size), agreement, signed, number, -len(old)


type Occurrences = list[tuple[int, int]]


def select(
    rows: list[Row], start: Row, j: int, candidates: Occurrences
) -> tuple[int, int] | None:
    """Return the best earlier paragraph and its cut by visible evidence only."""
    best = None
    found = None
    for i, u in reversed(candidates):
        if i < j - HISTORY:
            break
        if i >= j:
            raise ValueError("Not an earlier paragraph")
        r = match(start, rows[i][:u], rows[i][u : u + LIMIT], i)
        if r is not None and (best is None or r > best):
            found = i, u
            best = r
    return found


def eligible(
    page: str, base: int, rows: list[Row], counts: Counter[str]
) -> Iterator[Prompt]:
    """Supply a prefix until the cut and only complete paragraphs before it."""
    seen: dict[Row, Occurrences] = defaultdict(list)
    earlier: list[Row] = []
    for j, row in enumerate(rows):
        counts["all"] += max(0, len(row) - 3)
        cells = range(4, min(MAX_PREFIX, len(row)) + 1)
        counts["trial"] += len(cells)
        for cut in cells:
            same = seen.get(row[cut - SUFFIX : cut])
            if not same or same[-1][0] < j - HISTORY:
                continue
            counts["previous"] += 1
            source = select(earlier, row[:cut], j, same)
            if source is not None:
                i, u = source
                counts["selected"] += 1
                yield Prompt(
                    page, base + j, row[:cut], base + i, rows[i][:u], rows[i][u:]
                )
        for cut in cells:
            seen[row[cut - SUFFIX : cut]].append((j, cut))
        earlier.append(row)


def records(split: str) -> None:
    """Save every eligible opening, including those at the last position."""
    source = Articles(split)
    counts: Counter[str] = Counter()
    pages: Counter[str] = Counter()
    OUT.mkdir(exist_ok=True, parents=True)
    with (OUT / f"{split}.requests").open("w", encoding="utf-8") as f:
        for i in range(len(source)):
            p = source.at(i)
            rows = [tuple(row.split()) for row in source.paragraphs(p)]
            if any(END in row for row in rows):
                raise ValueError("Boundary collision")
            for prompt in eligible(p.page, p.first, rows, counts):
                pages[p.page] += 1
                f.write(prompt.show() + "\n")
            if i % 10000 == 9999:
                print(i + 1, counts, flush=True)
    print(split, len(source), counts, len(pages), pages.most_common(10))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    records(cli.parse_args().split)
