"""Recover concrete changed origins for a single correspondence from the source rows."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.intervals.phrase import starts
from ai.training.descriptions.meaning.prepare import WORK
from ai.training.descriptions.meaning.replay import HIT, load, packed, stream
from ai.training.descriptions.meaning.write.verify import fetch

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.meaning.replay import Phrase
    from ai.training.descriptions.meaning.write.score import Words


class Pair(NamedTuple):
    """Wording of an origin or a partnership, in the two respective rows."""

    x: Words
    y: Words


class Observation(NamedTuple):
    """A numbered placement, keeping the first target word of the origin."""

    page: int
    anchor: int
    dx: int
    dy: int

    @classmethod
    def unpack(cls, row: Phrase) -> Observation:
        """Recover the signs and distances without consulting the source articles."""
        page, anchor, shape = row[6:]
        x = shape % 4 + 1
        return cls(page, anchor, -x if shape % 8 < 4 else x, -1 if shape < 8 else 1)


class Positions(NamedTuple):
    """A possible start for the phrase and its unique origin in one row."""

    phrase: int
    origin: int

    @classmethod
    def match(
        cls, row: Words, phrase: Words, origin: Words, d: int
    ) -> Positions | None:
        """Require both intervals in full with the recorded displacement."""
        sites = starts(row, origin)
        if len(sites) != 1 or not d:
            return None
        i = sites[0]
        j = i + (len(origin) + d - 1 if d > 0 else d + 1 - len(phrase))
        if j < 0 or row[j : j + len(phrase)] != phrase:
            return None
        return cls(j, i)


def catalogue(root: Path, pair: Pair) -> tuple[Phrase, Phrase]:
    """Look up all words of the two intervals and preserve widths in the keys."""
    wanted = set(pair.x + pair.y)
    if any(not (1 <= len(part) <= 3) for part in pair):
        raise ValueError("Use one through three words on each side")
    with (root / "words").open(encoding="utf-8") as f:
        ids = {s: i for i, line in enumerate(f) if (s := line.strip()) in wanted}
    if set(ids) != wanted:
        raise ValueError("Unknown words in this query")
    return packed(tuple(ids[w] for w in pair.x)), packed(tuple(ids[w] for w in pair.y))


def bucket(x: Phrase) -> int:
    """Match the low six partition bits of the discovery files."""
    a, b, c = x
    return (((a * 1000003 + b) * 1000003 + c) * 11400714819323198485 >> 12) % 64


def choose(
    root: Path, pair: Pair, before: str, limit: int, page: int | None
) -> dict[int, list[Observation]]:
    """Take the first example per distinct origin ID in each permitted round."""
    if limit < 1:
        raise ValueError("Choose a positive number of examples")
    x, y = catalogue(root, pair)
    selected = {}
    if before == "A":
        stages = (1,)
        end = 2
    elif before == "B":
        stages = (1, 2)
        end = 3
    else:
        stages = (1, 2, 3, 4)
        end = 5
    for phase in stages:
        sample = []
        seen = set()
        for row in stream(root / f"hits{phase}.{bucket(x)}", HIT):
            if row[:3] != x or row[3:6] != y or row[6] % 5 >= end:
                continue
            item = Observation.unpack(row)
            if (page is not None and item.page != page) or item.anchor in seen:
                continue
            seen.add(item.anchor)
            sample.append(item)
            if len(sample) >= limit:
                break
        selected[phase] = sample
    return selected


class Candidates(NamedTuple):
    """Possible changed alignments come only from the two earlier elections."""

    origins: dict[int, dict[int, list[Pair]]]
    names: dict[int, str]

    @classmethod
    def read(cls, root: Path, chosen: dict[int, list[Observation]]) -> Candidates:
        """Translate only eligible expressions and the literal origins needed."""
        labels = {i.anchor for group in chosen.values() for i in group}
        books = {2: load(root, "A"), 3: load(root, "B")}
        for book in books.values():
            for right, lefts in book.items():
                labels.update(right)
                for left in lefts:
                    labels.update(left)
        with (root / "words").open(encoding="utf-8") as f:
            names = {i: line.strip() for i, line in enumerate(f) if i in labels}
        origins: dict[int, dict[int, list[Pair]]] = {}
        for phase, book in books.items():
            lookup: dict[int, list[Pair]] = defaultdict(list)
            for right, lefts in book.items():
                for left in lefts:
                    lookup[right[0]].append(
                        Pair(
                            tuple(names[i] for i in left),
                            tuple(names[i] for i in right),
                        )
                    )
            origins[phase] = lookup
        return cls(origins, names)

    def allowed(self, phase: int, found: Observation) -> list[Pair]:
        """Use a common spelling as the only option for a literal alignment."""
        if phase in {1, 4}:
            k = (self.names[found.anchor],)
            return [Pair(k, k)]
        return self.origins[phase][found.anchor]


def recover(
    p: Words, d: Words, pair: Pair, options: list[Pair], hit: Observation
) -> Iterator[tuple[Pair, Positions, Positions]]:
    """Return every compatible placement for this compact observation."""
    if any(w in d for w in pair.x) or any(w in p for w in pair.y):
        raise ValueError("Ineligible candidate")
    for origin in options:
        left = Positions.match(p, pair.x, origin.x, hit.dx)
        right = Positions.match(d, pair.y, origin.y, hit.dy)
        if left and right:
            yield origin, left, right


def display(split: str, trial: Pair, chosen: dict[int, list[Observation]]) -> None:
    """Give article numbers and the complete origin spellings, without quotations."""
    pages = sorted({h.page for group in chosen.values() for h in group})
    prose = fetch(split, "first", pages)
    brief = fetch(split, "clean", pages)
    candidates = Candidates.read(WORK / split, chosen)
    print("phase\tpage\tshared\tP_origin\tD_origin\ti\tj\tp\tq\tdx\tdy")
    for phase, examples in chosen.items():
        for h in examples:
            p = tuple(prose[h.page].split())
            d = tuple(brief[h.page].split())
            options = candidates.allowed(phase, h)
            matches = list(recover(p, d, trial, options, h))
            if not matches:
                raise ValueError("No source-row witness for recorded placement")
            for origin, left, right in matches:
                print(
                    phase,
                    h.page,
                    len(set(p) & set(d)),
                    " ".join(origin.x),
                    " ".join(origin.y),
                    left.phrase,
                    right.phrase,
                    left.origin,
                    right.origin,
                    h.dx,
                    h.dy,
                    sep="\t",
                )


def main() -> None:
    """Inspect early evidence on A or A and B, or all discovery and reserve rounds."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("x")
    parser.add_argument("y")
    parser.add_argument("--before", choices=("A", "B", "all"), default="all")
    parser.add_argument("--limit", type=int, default=3)
    parser.add_argument("--page", type=int)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    split = "dev" if args.pilot else "train"
    x: str = args.x
    y: str = args.y
    pair = Pair(tuple(x.casefold().split()), tuple(y.casefold().split()))
    chosen = choose(WORK / split, pair, args.before, args.limit, args.page)
    display(split, pair, chosen)


if __name__ == "__main__":
    main()
