"""Use only the short description to offer the longer row's two ends and interval."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from contextlib import ExitStack
from dataclasses import dataclass, field
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.intervals.learn import folder
from ai.training.descriptions.meaning.prepare import DATA
from ai.training.descriptions.meaning.write.effects import records
from ai.training.descriptions.meaning.write.score import lines

if TYPE_CHECKING:
    from _csv import Writer
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.meaning.write.effects import Trace
    from ai.training.descriptions.meaning.write.score import Words


class Policy(NamedTuple):
    """Require enough other origins and ask which interval to try."""

    book: str = "main"
    minimum: int = 2
    retain: bool = False
    by_articles: bool = False
    limit: int = 128


POLICIES = {
    "varied": Policy(),
    "one": Policy(minimum=1),
    "counts": Policy(by_articles=True),
    "counts_one": Policy(by_articles=True, minimum=1),
    "same": Policy(retain=True),
    "direct": Policy(book="direct"),
    "joint": Policy(book="joint"),
    "narrow": Policy(limit=32),
}


class Roles(NamedTuple):
    """The two intervals and their relationship to a common Mass."""

    x: Words
    y: Words
    dx: int
    dy: int

    @classmethod
    def read(cls, row: Trace) -> Roles:
        """Restore signed distances and ordered Masses."""
        return cls(
            tuple(row["x"].split()),
            tuple(row["y"].split()),
            int(row["dx"]),
            int(row["dy"]),
        )


class Shape(NamedTuple):
    """A location for the two proposed partners in a new short text."""

    role: Roles
    q: int
    anchor: str
    fraction: Fraction


class Proposal(NamedTuple):
    """The most supported contents at one pair of end positions."""

    gap: Words
    variation: int
    articles: int
    page: int
    earlier: str

    def order(self, policy: Policy) -> tuple[int, int, int]:
        """Order by distinct origins or by articles, then prefer the earliest witness."""
        a, b = self.variation, self.articles
        return (-b, -a, self.page) if policy.by_articles else (-a, -b, self.page)


class Answer(NamedTuple):
    """Select a complete phrase at one of the supplied opportunities."""

    shape: Shape
    words: Proposal
    seen: bool

    def rank(self) -> tuple[Fraction, int, int, int, int, int, Words, Words]:
        """Break ties with visible positions and spellings."""
        shape = self.shape
        x, y = shape.role.x, shape.role.y
        return (
            -shape.fraction,
            -self.words.variation,
            -self.words.articles,
            shape.q,
            -len(y),
            -len(x),
            x,
            y,
        )

    def report(self) -> list[str | int]:
        """Retain the witness and placement separately from the prose outcome."""
        s = self.shape
        w = self.words
        return [
            " ".join(s.role.x),
            " ".join(s.role.y),
            s.role.dx,
            s.role.dy,
            s.q,
            s.anchor,
            " ".join(w.gap),
            w.earlier,
            w.page,
            w.variation,
            w.articles,
            int(self.seen),
        ]


@dataclass
class Filling:
    """Count one observation per earlier article and observations per shared Mass."""

    gap: Words
    count: Counter[str] = field(default_factory=Counter)
    n: int = 0
    first: list[tuple[int, str]] = field(default_factory=list)

    def add(self, page: int, word: str) -> None:
        """Remember the earliest two articles with different anchors."""
        if self.n and self.first[-1][0] >= page and not self.count[word]:
            raise ValueError("Out-of-order witness")
        if not self.count[word] and len(self.first) < 2:
            self.first.append((page, word))
        self.n += 1
        self.count[word] += 1

    def candidate(self, word: str, policy: Policy) -> Proposal | None:
        """Leave out all observations using the requested anchor if required."""
        leave = self.count[word] if not policy.retain else 0
        distinct = len(self.count) - int(bool(leave))
        if distinct < policy.minimum:
            return None
        page, earlier = self.first[int(bool(leave) and self.first[0][1] == word)]
        return Proposal(self.gap, distinct, self.n - leave, page, earlier)


@dataclass
class Library:
    """No prose from a new request can enter this table."""

    lookup: dict[Words, list[tuple[Roles, Fraction]]] = field(
        default_factory=lambda: defaultdict(list)
    )
    gaps: dict[Roles, dict[Words, Filling]] = field(
        default_factory=lambda: defaultdict(dict)
    )

    def add(self, row: Trace) -> None:
        """Retain the complete interior, including punctuation."""
        role = Roles.read(row)
        gap = tuple(row["gap"].split())
        if not gap or len(gap) + 1 != abs(role.dx):
            raise ValueError("Inconsistent distance")
        self.gaps[role].setdefault(gap, Filling(gap)).add(int(row["page"]), row["k"])

    def positions(self, short: Words) -> Iterator[Shape]:
        """Enumerate all unique visible placements with the required neighboring Mass."""
        slots: dict[Words, list[int]] = defaultdict(list)
        for i in range(len(short)):
            for j in range(i + 1, min(i + 3, len(short)) + 1):
                slots[short[i:j]].append(i)
        for y, sites in slots.items():
            if len(sites) != 1:
                continue
            i = sites[0]
            for role, rate in self.lookup.get(y, ()):
                if not set(short).isdisjoint(role.x):
                    continue
                j = i - 1 if role.dy > 0 else i + len(y)
                if not 0 <= j < len(short):
                    continue
                k = short[j]
                if len(k) >= 2 and k.isalpha() and short.count(k) == 1:
                    yield Shape(role, i, k, rate)

    def choose(self, shape: Shape, policy: Policy) -> Answer | None:
        """Choose a gap for one role, filtering evidence before the ballot."""
        if shape.fraction * policy.limit < 1:
            return None
        blocks = self.gaps.get(shape.role, {})
        offered = [
            p
            for block in blocks.values()
            if (p := block.candidate(shape.anchor, policy))
        ]
        if not offered:
            return None
        best = min(offered, key=lambda p: p.order(policy))
        return Answer(
            shape, best, any(shape.anchor in block.count for block in blocks.values())
        )

    def alternatives(self, answer: Answer) -> Iterator[Words]:
        """Give each other partnership at identical displacements one proposal."""
        shape = answer.shape
        for roles in self.lookup.values():
            for role, fraction in roles:
                if role == shape.role or (role.dx, role.dy) != (
                    shape.role.dx,
                    shape.role.dy,
                ):
                    continue
                candidate = self.choose(
                    Shape(role, 0, shape.anchor, fraction), POLICIES["varied"]
                )
                if candidate:
                    yield candidate.words.gap


def libraries(directory: Path) -> dict[str, Library]:
    """R observations are shared when the same positions were elected."""
    shared = Library()
    for row in records(directory / "sites.tsv"):
        shared.add(row)
    books = {name: Library(gaps=shared.gaps) for name in ("main", "direct", "joint")}
    for row in records(directory / "roles.tsv"):
        role = Roles.read(row)
        books[row["method"]].lookup[role.y].append(
            (role, Fraction(int(row["n"]), int(row["exposure"])))
        )
    return books


HEADER = (
    "page",
    "status",
    "x",
    "y",
    "dx",
    "dy",
    "q",
    "k",
    "gap",
    "earlier",
    "donor",
    "variation",
    "articles",
    "seen",
)


def write(directory: Path, split: str, *, pilot: bool) -> None:
    """Commit one placement or one pass per supplied description and method."""
    books = libraries(directory)
    responses = directory / split
    responses.mkdir(exist_ok=True)
    counts: Counter[str] = Counter()
    with ExitStack() as stack:

        def writer(name: str) -> Writer:
            file = stack.enter_context(
                (responses / (name + ".tsv")).open("w", encoding="utf-8", newline="")
            )
            return csv.writer(file, delimiter="\t", lineterminator="\n")

        sheets = {method: writer(method) for method in POLICIES}
        for sheet in sheets.values():
            sheet.writerow(HEADER)
        alternatives = writer("other")
        alternatives.writerow(("page", "gap", "votes"))
        for i, short in enumerate(lines(DATA / (split + ".clean.txt"))):
            if pilot and i % 10 != 9:
                continue
            positions = {
                name: list(book.positions(short)) for name, book in books.items()
            }
            for method, policy in POLICIES.items():
                book = books[policy.book]
                shapes = positions[policy.book]
                choices = [a for shape in shapes if (a := book.choose(shape, policy))]
                if not choices:
                    status = (
                        "unsupported" if shapes else "no_site" if short else "missing"
                    )
                    sheets[method].writerow([i, status, *([""] * (len(HEADER) - 2))])
                    continue
                chosen = min(choices, key=Answer.rank)
                sheets[method].writerow([i, "issue", *chosen.report()])
                counts[method] += 1
                if method == "varied":
                    votes = Counter(book.alternatives(chosen))
                    for gap, v in sorted(votes.items()):
                        alternatives.writerow((i, " ".join(gap), v))
    print(counts)


def main() -> None:
    """Read only the released short rows and earlier observations."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        raise ValueError("No pilot on test")
    write(folder(pilot=args.pilot), args.split, pilot=args.pilot)


if __name__ == "__main__":
    main()
