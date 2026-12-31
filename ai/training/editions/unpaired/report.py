"""Pool writing results separately for the two new texts and the mixed directions."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.unpaired.cohort import OUT, PILOT, TEST, directions, selection
from ai.training.editions.unpaired.controls import CONDITIONS
from ai.training.editions.unpaired.recovery import table
from ai.training.editions.unpaired.write.reference import PANELS
from ai.training.editions.unpaired.write.run import OUT as LEDGERS
from ai.training.editions.unpaired.write.run import WRITERS
from ai.training.editions.unpaired.write.score import BY_BOOK, PAIRED

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


FOCUS = "second"
OTHER = (
    ("equalsecond", "equalfirst"),
    ("third", "unused"),
    ("third", "divide"),
    ("source", "verified"),
    ("target", "verified"),
    ("oracle", "source"),
    ("oracle", "target"),
    ("oracle", "verified"),
    ("oracle", "quota"),
)
PANELS_PAIRED = (
    "new",
    "six",
    "hard",
    "start_six",
    "start_full",
    "start_changed",
    "start_two_new",
    "k6_six",
    "k6_hard",
    "k6_full",
    "k6_two_new",
)


def label(condition: str, method: str) -> str:
    """Abbreviate the main writer in comparisons."""
    return condition if method == "strong" else f"{condition}.{method}"


def rows(path: Path, header: tuple[str, ...], direction: str) -> Iterator[list[str]]:
    """Reject mixed directions and missing columns."""
    with path.open(encoding="utf-8") as f:
        if tuple(next(f).split()) != header:
            raise ValueError(f"Wrong columns in {path}")
        for line in f:
            values = line.rstrip("\n").split("\t")
            if values[0] != direction or len(values) != len(header):
                raise ValueError(f"Unexpected record in {path}")
            yield values[1:]


class Cell(NamedTuple):
    """Outcomes at one set of openings, comparing the main writer with another."""

    n: int
    exact: int
    differ: int
    gains: int
    losses: int


class Contrast(NamedTuple):
    """Require both marginal and paired counts for the same prompts."""

    n: int
    exact: int
    other: int
    gains: int
    losses: int

    def check(self) -> None:
        """Ensure the four possible answer outcomes are all nonnegative."""
        if (
            self.exact - self.other != self.gains - self.losses
            or self.gains > self.exact
            or self.losses > self.other
            or self.gains + self.other > self.n
            or min(self) < 0
        ):
            raise ValueError(f"Inconsistent paired counts {self}")


@dataclass
class Reading:
    """Keep book-level paired contrasts for one direction and totals for all arms."""

    books: tuple[str, ...]
    totals: Counter[tuple[str, str]]
    contrasts: dict[tuple[str, str, str, str], Contrast]
    differences: Counter[tuple[str, str]]

    @classmethod
    def read(cls, root: Path, direction: str) -> Reading:
        """Check counts supplied by the scorer, including the number of books."""
        cells: dict[tuple[str, str, str], Cell] = {}
        totals: Counter[tuple[str, str]] = Counter()
        differences: Counter[tuple[str, str]] = Counter()
        books: set[str] = set()
        for book, panel, name, writer, *ns in rows(
            root / "by_book.tsv", BY_BOOK, direction
        ):
            method = label(name, writer)
            key = book, panel, method
            if (
                key in cells
                or name not in CONDITIONS
                or writer not in WRITERS
                or panel not in PANELS
            ):
                raise ValueError(f"Unexpected method {key}")
            c = Cell(*map(int, ns))
            cells[key] = c
            books.add(book)
            if method == FOCUS:
                totals[("available", panel)] += c.n
            totals[(method, panel)] += c.exact
            differences[(method, panel)] += c.differ
        expected = len(books) * len(PANELS) * len(CONDITIONS) * len(WRITERS)
        if not cells or len(cells) != expected:
            raise ValueError("Missing book or condition cells")
        comparisons: dict[tuple[str, str, str, str], Contrast] = {}
        for (book, panel, method), c in cells.items():
            lead = cells[(book, panel, FOCUS)]
            result = Contrast(c.n, lead.exact, c.exact, c.gains, c.losses)
            result.check()
            if lead.n != c.n or not c.gains + c.losses <= c.differ <= c.n:
                raise ValueError("Mismatch in openings compared")
            if panel in PANELS_PAIRED and (
                method in CONDITIONS
                or method.partition(".")[0] == FOCUS
                or method in {"oracle.pivot", "oracle.loose"}
            ):
                comparisons[(book, panel, FOCUS, method)] = result
        for book, panel, name, other, n, a, b in rows(
            root / "paired.tsv", PAIRED, direction
        ):
            if panel not in PANELS_PAIRED or (name, other) not in OTHER:
                continue
            x, y = cells[(book, panel, name)], cells[(book, panel, other)]
            result = Contrast(int(n), x.exact, y.exact, int(a), int(b))
            result.check()
            if result.n != x.n or (book, panel, name, other) in comparisons:
                raise ValueError("Unmatched paired table")
            comparisons[(book, panel, name, other)] = result
        return cls(tuple(sorted(books)), totals, comparisons, differences)


def comparisons() -> Iterator[tuple[str, str]]:
    """Compare direct discovery, alternative writers and paths to known pairs."""
    for name in CONDITIONS:
        if name != FOCUS:
            yield FOCUS, name
    for name in WRITERS:
        if name != "strong":
            yield FOCUS, label(FOCUS, name)
    for name in ("oracle.pivot", "oracle.loose"):
        yield FOCUS, name
    yield from OTHER


def combined(records: list[Reading], panel: str, a: str, b: str) -> tuple[object, ...]:
    """Sum outcomes within the same book before counting books up and down."""
    books: Counter[str] = Counter()
    better = worse = 0
    n = x = y = wins = losses = 0
    for record in records:
        net = 0
        for book in record.books:
            row = record.contrasts[(book, panel, a, b)]
            n += row.n
            x += row.exact
            y += row.other
            wins += row.gains
            losses += row.losses
            if row.n:
                books[book] += row.gains - row.losses
                net += row.gains - row.losses
        better += net > 0
        worse += net < 0
    ups = sum(z > 0 for z in books.values())
    downs = sum(z < 0 for z in books.values())
    changes = sum(record.differences[(b, panel)] for record in records)
    return (
        n,
        x,
        y,
        wins,
        losses,
        changes if a == FOCUS else "-",
        better,
        worse,
        len(books),
        ups,
        downs,
    )


def results(pairs: tuple[str, ...], out: Path = OUT, source: Path = LEDGERS) -> None:
    """Separate pilot, new-to-new and mixed-edition results."""
    stage = "pilot" if pairs == PILOT else "test"
    records = {key: Reading.read(source / key, key) for key in directions(pairs)}
    groups = {key: [record] for key, record in records.items()}
    if pairs == TEST:
        groups["fresh"] = [records[key] for key in directions(TEST[:1])]
        groups["mixed"] = [records[key] for key in directions(TEST[1:])]
    elif pairs == PILOT:
        groups["pilot"] = list(records.values())
    numbers: list[tuple[object, ...]] = []
    paired: list[tuple[object, ...]] = []
    for key, group in groups.items():
        totals: Counter[tuple[str, str]] = Counter()
        for record in group:
            totals.update(record.totals)
        names = ["available", *(label(c, w) for c in CONDITIONS for w in WRITERS)]
        for method in names:
            numbers.append(
                (key, method, *(totals[(method, panel)] for panel in PANELS))
            )
        for panel in PANELS_PAIRED:
            for a, b in comparisons():
                paired.append((key, panel, a, b, *combined(group, panel, a, b)))
    table(out / f"{stage}.writing.tsv", ("direction", "method", *PANELS), numbers)
    table(
        out / f"{stage}.comparisons.tsv",
        (
            "direction",
            "panel",
            "method",
            "baseline",
            "n",
            "exact",
            "other",
            "gains",
            "losses",
            "different",
            "directions_up",
            "directions_down",
            "books",
            "books_up",
            "books_down",
        ),
        paired,
    )


if __name__ == "__main__":
    results(selection(__doc__))
