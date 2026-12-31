"""Recount every training pair and both directions without keeping the full raw matrix in RAM."""

from __future__ import annotations

import argparse
from bisect import bisect_left
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, groupby, pairwise
from operator import itemgetter
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import mapped
from ai.training.revisions.meaning.check_matrix import (
    Row,
    direct,
    occupied,
    paths,
)
from ai.training.revisions.meaning.evidence import (
    NA,
    POSITIONS,
    Arc,
    Pathway,
    Usage,
    ballots,
    matrix,
)
from ai.training.revisions.meaning.lookup import Pairs
from ai.training.revisions.meaning.positions import DATA, DISTINCT, ROW, spelling

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.meaning.check_matrix import Pages, Rows, Visits
    from ai.training.revisions.meaning.evidence import Links, Numbers

SAMPLE = Struct("<5I")
RANGE = Struct("<2I")
type Ballot = tuple[int, int, int, Numbers]


def ordered(x: int, y: int) -> int:
    """Use ascending unsigned IDs for the address of a pair."""
    return (min(x, y) << 32) | max(x, y)


def events(folder: Path) -> Iterator[Rows]:
    """Sort only the address of a row and keep the original measurements on disk."""
    with mapped(folder / "edits") as data:
        if len(data) // ROW.size > NA:
            raise ValueError("Address out of bounds")
        index = sorted(
            (ordered(int(p[1]), int(p[2])) << 32) | i
            for i, p in enumerate(ROW.iter_unpack(data))
        )
        for _, addresses in groupby(index, key=lambda word: word >> 32):
            rows: Rows = []
            for address in addresses:
                p, x, y, a, b, c, d, flags, line = ROW.unpack_from(
                    data, (address & NA) * ROW.size
                )
                rows.append(Row(p, x, y, (a, b, c, d), flags, line))
            yield rows


@dataclass(slots=True)
class Frequency:
    """Count unexplained asymmetry separately from links admitted both ways."""

    pairs: int = 0
    low_only: int = 0
    high_only: int = 0
    both: int = 0
    neither: int = 0
    unequal_positive: int = 0
    both_independent: int = 0

    def add(self, first: int, second: int, *, independent: bool) -> None:
        """Track direction relative to ID order, not a label."""
        self.pairs += 1
        self.low_only += bool(first and not second)
        self.high_only += bool(second and not first)
        self.both += bool(first and second)
        self.neither += not (first or second)
        self.unequal_positive += bool(first and second and first != second)
        self.both_independent += independent

    def report(self, kind: str) -> None:
        """Verify that every possible directional relationship was counted."""
        if (
            self.low_only + self.high_only + self.both + self.neither != self.pairs
            or self.both_independent > self.both
        ):
            raise ValueError("Directional counts do not reconcile")
        print(
            kind,
            self.pairs,
            self.low_only,
            self.high_only,
            self.both,
            self.neither,
            self.unequal_positive,
            self.both_independent,
            flush=True,
        )


class Network:
    """Represent all direct links and only the page sets needed to build indirect ones."""

    def __init__(self, folder: Path) -> None:
        """Use spellings directly when reconstructing strict and Collection flags."""
        self.folder = folder
        self.words = (folder / "centers").read_text(encoding="utf-8").splitlines()
        self.neighbors: dict[int, dict[int, int]] = defaultdict(dict)
        self.observed: set[int] = set()
        self.pages: Pages = defaultdict(set)

    def direct(self) -> None:
        """Regroup the original edits and compare every direct field and pair address."""
        tally = Frequency()
        for rows, (link, _) in zip(
            events(self.folder), matrix(self.folder, "arcs"), strict=True
        ):
            expected = direct(rows, self.words)
            if link != expected:
                raise ValueError((link, expected))
            x, y = expected.x, expected.y
            self.observed.add(ordered(x, y))
            tally.add(
                expected.forward,
                expected.backward,
                independent=bool(
                    expected.forward and expected.backward and expected.pages >= 2
                ),
            )
            if expected.pages >= 2:
                self.neighbors[x][y] = expected.pages
                self.neighbors[y][x] = expected.pages
                for item in rows:
                    self.pages[(item.x, item.y)].add(item.page)
        tally.report("direct")

    def eligible(self, x: int, y: int, z: int) -> bool:
        """Require an unseen pair, eligible spellings and four distinct articles."""
        if ordered(x, y) in self.observed or not spelling(self.words[x], self.words[y]):
            return False
        if max(self.neighbors[z][x], self.neighbors[z][y]) >= 4:
            return True
        return (
            len(
                self.pages[(x, z)]
                | self.pages[(z, x)]
                | self.pages[(y, z)]
                | self.pages[(z, y)]
            )
            >= 4
        )

    def indirect(self) -> None:
        """Generate allowed pairs in the opposite traversal order from the original counter."""
        via: dict[int, list[int]] = defaultdict(list)
        for z in sorted(self.neighbors):
            alternatives = self.neighbors[z]
            if len(alternatives) <= 64:
                for x, y in combinations(sorted(alternatives), 2):
                    if self.eligible(x, y, z):
                        via[ordered(x, y)].append(z)
        tally = Frequency()
        for address, (record, _) in zip(
            sorted(via), matrix(self.folder, "pathways"), strict=True
        ):
            expected = paths(
                (address >> 32, address & NA), via[address], self.pages, self.words
            )
            if record != expected:
                raise ValueError((record, expected))
            tally.add(
                expected.chain, expected.reverse, independent=bool(expected.mutual)
            )
        tally.report("indirect")


def links(folder: Path) -> None:
    """Compare all direct and indirect observations, including directed evidence."""
    network = Network(folder)
    print(
        "kind pairs smaller_to_larger_only larger_to_smaller_only both neither unequal_positive reciprocal"
    )
    network.direct()
    network.indirect()


def usage(folder: Path) -> None:
    """Validate every retained ordinary sample and recompute all nine overlap counts."""
    with mapped(folder / "edits") as edits:
        excluded = {int(row[0]) for row in ROW.iter_unpack(edits)}
    bounds = (folder / "ranges").read_bytes()
    with mapped(folder / "samples") as samples:

        @lru_cache(maxsize=4096)
        def visits(k: int) -> Visits:
            a, _ = RANGE.unpack_from(bounds, k * RANGE.size)
            b, _ = RANGE.unpack_from(bounds, (k + 1) * RANGE.size)
            rows = samples[a * SAMPLE.size : b * SAMPLE.size]
            return {p: (i, j, n, m) for p, i, j, n, m in SAMPLE.iter_unpack(rows)}

        count = 0
        for k, ((a, total), (b, _)) in enumerate(pairwise(RANGE.iter_unpack(bounds))):
            frame = visits(k)
            if (
                a != count
                or len(frame) != b - a
                or len(frame) != min(64, total)
                or not excluded.isdisjoint(frame)
                or not all(u < v for u, v in pairwise(frame))
            ):
                raise ValueError(("Invalid sample", k))
            count += len(frame)
        if len(samples) != count * SAMPLE.size:
            raise ValueError("Extra ordinary sample")
        print("excluded_articles sampled_positions", flush=True)
        print(len(excluded), count, flush=True)
        print("kind usage_records shared_article_removed unequal_position_counts")
        for kind in ("arcs", "pathways"):
            n = shared = different = 0
            for row, stored in matrix(folder, kind):
                a, b = visits(row.x), visits(row.y)
                expected = occupied(a, b)
                if stored != expected:
                    raise ValueError((kind, row.x, row.y, stored, expected))
                n += 1
                shared += bool(expected.common)
                different += expected.left != expected.right
            print(kind, n, shared, different, flush=True)
        visits.cache_clear()


def agreement(link: Links, w: Usage, frequency: int) -> Numbers:
    """Project one orientation after independently reversing the raw record."""
    controls = (frequency, w.signed, w.plain, w.both, w.far, w.reflected, w.flipped)
    if isinstance(link, Arc):
        p = link.pages
        limit = min(link.forward, link.backward, p // 2)
        return (
            p,
            link.changes,
            min(link.outer, p),
            min(link.inner, p),
            link.forward,
            link.backward,
            limit,
            p if limit > 0 else 0,
            p if link.separated else 0,
            link.single,
            link.stable,
            link.shifted,
            link.lower,
            link.caps,
            *controls,
        )
    return (
        link.count,
        link.best,
        link.chain,
        link.reverse,
        link.before,
        link.after,
        link.strict_arms,
        link.mutual,
        *controls,
    )


def reverse(link: Links) -> Links:
    """Interchange asymmetric fields while preserving all symmetric measurements."""
    if isinstance(link, Arc):
        return link._replace(
            x=link.y,
            y=link.x,
            forward=link.backward,
            backward=link.forward,
            first=link.second,
            second=link.first,
        )
    return link._replace(x=link.y, y=link.x, chain=link.reverse, reverse=link.chain)


class Table:
    """Mark both directions exactly once and check each directed lookup."""

    def __init__(self, folder: Path, role: str) -> None:
        """Reuse the numeric lookup and check its orientation against the raw file."""
        self.kind = Arc if role == "arcs" else Pathway
        self.lookup = Pairs(folder, role)
        self.position = mapped(folder / (role + ".positions"))
        self.seen = bytearray(len(self.lookup.keys))
        self.frequency = memoryview((folder / "ranges").read_bytes()).cast("I")[1::2]

    def verify(self, row: Ballot) -> None:
        """Check every numeric field and reject repeated or unconfirmed evidence."""
        x, y, flags, values = row
        k = ordered(x, y)
        i = bisect_left(self.lookup.keys, k)
        if i == len(self.seen) or self.lookup.keys[i] != k or x == y:
            raise ValueError("Missing edge")
        direction = 1 if x < y else 2
        if self.seen[i] & direction:
            raise ValueError("Repeated edge")
        self.seen[i] |= direction
        raw = self.kind(
            *self.lookup.size.unpack_from(self.lookup.rows, i * self.lookup.size.size)
        )
        oriented = raw if x < y else reverse(raw)
        if oriented != self.lookup.find(x, y) or oriented.flags != flags:
            raise ValueError("Orientation mismatch")
        w = Usage(*POSITIONS.unpack_from(self.position, i * POSITIONS.size))
        if agreement(oriented, w, self.frequency[y]) != values:
            raise ValueError(("Support disagreement", x, y))


def winners(rows: list[Ballot]) -> Numbers:
    """Take a positive winner only if exactly one partner has the maximum."""
    if len(rows) == 1:
        _, y, _, values = rows[0]
        return tuple(y if v else 0 for v in values)
    answers = []
    for column in zip(*(r[3] for r in rows), strict=True):
        best = max(column)
        answers.append(
            rows[column.index(best)][1] if best > 0 and column.count(best) == 1 else 0
        )
    return tuple(answers)


def reissue(folder: Path, kind: str) -> None:
    """Check the count and every unique positive decision against all offered partners."""
    evidence = Table(folder, kind)
    choices = ballots(folder, kind, "choices")
    last = count = passed = abstained = 0
    for x, batch in groupby(ballots(folder, kind, "scores"), key=itemgetter(0)):
        if x <= last:
            raise ValueError("Origin order mismatch")
        last = x
        group = list(batch)
        for row in group:
            evidence.verify(row)
        for narrow, options in enumerate(
            (group, [r for r in group if r[2] & DISTINCT])
        ):
            if options:
                expected = winners(options)
                if next(choices) != (x, narrow, len(options), expected):
                    raise ValueError((kind, x, narrow))
                count += 1
                passed += len(expected)
                abstained += expected.count(0)
    if next(choices, None) is not None or any(x != 3 for x in evidence.seen):
        raise ValueError("Unreconciled coverage")
    print(kind, 2 * len(evidence.seen), count, passed, abstained, flush=True)


def choices(folder: Path) -> None:
    """Check every partner and final recorded choice, including abstention."""
    print("kind directed_supports decision_rows individual_choices abstained")
    for role in ("arcs", "pathways"):
        reissue(folder, role)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("links", "usage", "choices"))
    parser.add_argument("split", choices=("dev", "train"))
    a = parser.parse_args()
    {"links": links, "usage": usage, "choices": choices}[a.step](DATA / a.split)
