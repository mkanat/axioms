"""Exchange two number positions while retaining the complete inventory of Masses."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple, Self

from ai.training.simple.reading.corpus import (
    BOUND,
    Corpus,
    display,
    fold,
    path,
    rank,
    rows,
    words,
)
from ai.training.simple.reading.packets import Trial

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.simple.reading.corpus import (
        Key,
        Words,
    )
    from ai.training.simple.reading.packets import Display

MAXIMUM = 48
MASK = "□"
SUPPORT = ("both", "separate", "left", "right", "neither")
CONDITIONS = ("original", "exchange", "withhold")
type Frame = tuple[str, str, str]


def number(w: str) -> bool:
    """Admit strings of four ASCII digits, without interpreting them as dates."""
    return len(w) == 4 and w.isascii() and w.isdigit()


def frame(row: Words, i: int) -> Frame:
    """Keep Start and End distinct from actual tokens."""
    return (row[i - 1] if i else "", row[i], row[i + 1] if i + 1 < len(row) else "")


class Witnesses(NamedTuple):
    """Keep both the independent cells and direct three-position observations."""

    pairs: set[Frame]
    left: set[tuple[str, str]]
    right: set[tuple[str, str]]

    @classmethod
    def build(cls, lines: Iterable[str]) -> Self:
        """Retain all three-position frames in Simple training around a number."""
        all_sites: set[Frame] = set()
        for line in lines:
            sequence = fold(words(line))
            all_sites.update(
                frame(sequence, i) for i, w in enumerate(sequence) if number(w)
            )
        return cls(
            all_sites,
            {(left, x) for left, x, _ in all_sites},
            {(x, r) for _, x, r in all_sites},
        )

    def strength(self, f: Frame, y: str) -> str:
        """Check whether x and y occur at the same offsets from these neighbors."""
        left, x, r = f
        a, b = (
            (left, x) in self.left and (left, y) in self.left,
            (x, r) in self.right and (y, r) in self.right,
        )
        if a and b:
            return (
                "both" if f in self.pairs and (left, y, r) in self.pairs else "separate"
            )
        if a:
            return "left"
        return "right" if b else "neither"


class Site(NamedTuple):
    """The first use in the proposed statement and the two unique positions available."""

    pivot: int
    original: int
    other: int


def positions(source: Words, simple: Words) -> list[Site]:
    """All x,y pairs permitted by the presence and uniqueness checks."""
    counts = Counter(source)
    unique = {x: i for i, x in enumerate(source) if number(x) and counts[x] == 1}
    return [
        Site(p, unique[x], j)
        for p, x in enumerate(simple[:BOUND])
        if x in unique and x not in simple[:p]
        for y, j in unique.items()
        if x != y and y not in simple[:p]
    ]


class Exchange(NamedTuple):
    """Observe all six controlled alternatives before receiving any judgment."""

    who: Key
    source: Words
    simple: Words
    site: Site
    strength: str

    @property
    def x(self) -> str:
        """Value which the author wrote at the target location."""
        return self.source[self.site.original]

    @property
    def y(self) -> str:
        """A different value on the very same page."""
        return self.source[self.site.other]

    def change(self, condition: str) -> Words:
        """Intervene only on the two preselected positions."""
        if condition == "original":
            return self.source
        out = list(self.source)
        if condition == "exchange":
            out[self.site.original], out[self.site.other] = self.y, self.x
        elif condition == "withhold":
            out[self.site.original] = out[self.site.other] = MASK
        else:
            raise ValueError(condition)
        return tuple(out)

    def show(self, w: str) -> str:
        """Clip before the next occurrence of either tested value."""
        k = self.site.pivot
        end = k + 1
        while (
            end < len(self.simple)
            and end <= k + 8
            and self.simple[end] not in {self.x, self.y}
        ):
            end += 1
        tail = ("…",) if end < len(self.simple) else ()
        return display((*self.simple[:k], f"⟦{w}⟧", *self.simple[k + 1 : end], *tail))

    def trial(self) -> Trial:
        """Cross both values with the two complete and the incomplete source."""
        options: dict[str, Display | None] = {}
        for condition in CONDITIONS:
            for value, w in (("x", self.x), ("y", self.y)):
                options[f"{condition}_{value}"] = (
                    display(self.change(condition)),
                    self.show(w),
                )
        return Trial(self.who, self.strength, options)


def cohort(part: str) -> list[Exchange]:
    """Take one pair per article in hash order before matching to training evidence."""
    with path("train", "same", "simple.txt").open(encoding="utf-8") as lines:
        evidence = Witnesses.build(lines)
    out = []
    with Corpus(part) as c:
        for key, left, right in rows(part):
            if not c.eligible(key) or len(left) > 192 or not right:
                continue
            a, b = fold(left), fold(right)
            if any(
                char in token
                for row in (a, b)
                for token in row
                for char in ("□", "⟦", "⟧")
            ):
                continue
            sites = positions(a, b)
            if not sites:
                continue
            site = min(sites, key=lambda s, k=key: rank("site", k.code(), *s))
            support = evidence.strength(frame(b, site.pivot), a[site.other])
            out.append(Exchange(key, a, b, site, support))
    return out


def selected(cases: list[Exchange]) -> list[Exchange]:
    """Within an evidence level use the same stable order without quality checks."""

    def preference(x: Exchange) -> tuple[int, str]:
        group = SUPPORT.index(x.strength)
        return (group - (group >= 3), rank("swap", x.who.code()))

    return sorted(cases, key=preference)[:MAXIMUM]


def cell(case: Exchange) -> tuple[bool, bool]:
    """Classify order in the paragraph and order of the visible digit strings."""
    return case.site.original < case.site.other, case.x < case.y


def balanced(
    cases: list[Exchange],
    *,
    per_cell: int | None = None,
    exclude: frozenset[Key] = frozenset(),
) -> list[Exchange]:
    """Give both alternatives equal chances within each direction of numeric order."""
    groups = {(a, b): [] for a in (True, False) for b in (True, False)}
    for case in cases:
        if case.strength == "both" and case.who not in exclude:
            groups[cell(case)].append(case)
    n = min(map(len, groups.values()))
    if per_cell is not None:
        n = min(n, per_cell)
    return [
        item
        for group in groups.values()
        for item in sorted(group, key=lambda x: rank("balanced", x.who.code()))[:n]
    ]


def sample(part: str) -> list[Exchange]:
    """Report the denominator before taking the reading sample."""
    cases = cohort(part)
    print("Candidate number pairs", dict(Counter(x.strength for x in cases)))
    return selected(cases)


def challenge(
    part: str, cases: list[Exchange], *, per_cell: int | None = None
) -> list[Exchange]:
    """Keep a necessary reserve replication disjoint from the balanced challenge."""
    if part != "reserve":
        return balanced(cases, per_cell=per_cell)
    if len(cohort("test")) >= 32:
        return balanced(cases, per_cell=per_cell)
    used = frozenset(q.who for q in selected(cases))
    return balanced(cases, exclude=used, per_cell=per_cell)
