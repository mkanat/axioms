"""Score a fixed repetition comparison after original answers and draws are saved."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import product
from typing import TYPE_CHECKING

from ai.training.revisions.meaning.lookup import Lookup
from ai.training.revisions.meaning.positions import DATA, DISTINCT, MANY
from ai.training.revisions.meaning.review import Context, Tally, cases
from ai.training.revisions.meaning.witnesses.pairs import DRAWS, draw
from ai.training.revisions.meaning.witnesses.record import DIR, claims

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.meaning.review import Case
    from ai.training.revisions.meaning.witnesses.record import Claim


def slices(case: Case, context: Context) -> Iterator[str]:
    """Use held-out properties solely for reporting."""
    yield "all"
    if not case.adjacent:
        yield "fresh"
    if case.row.flags & DISTINCT:
        yield "strict"
    if case.row.flags & MANY:
        yield "collection"
    if context.dates[case.row.page][0] != case.row.revision:
        raise ValueError("Revision mismatch")
    if context.clear(case.row):
        yield "recent"


def cells(claim: Claim) -> Iterator[tuple[str, str]]:
    """Partition the differing choices by distinct articles and number of matches."""
    if not claim.changed:
        return
    labels = ["all", "one" if claim.pages == 1 else "many"]
    if claim.pages > 1:
        labels.append("varied" if claim.varied else "identical")
    matches = ("all", "1-2" if claim.matches <= 2 else "3-4", str(claim.matches))
    yield from product(matches, labels)


def amounts(t: Tally) -> str:
    """Report both directions and neither, with signs by source and article."""
    v = t.summary()
    net = t.gains - t.losses
    opposite = net - sum(min(0, x) for x in sorted(t.words.values())[:10])
    counts = (
        t.n,
        len(t.pages),
        len(t.words),
        t.issued,
        t.exact,
        t.exact - net,
        t.changed,
        t.gains,
        t.losses,
        t.changed - t.gains - t.losses,
        v[10],
        v[11],
        v[13],
        v[14],
        v[12],
        opposite,
    )
    return " ".join(map(str, counts))


class Measures:
    """Check alphanumeric answers and separate the secondary decision."""

    def __init__(self) -> None:
        """Keep only original disagreements in the first comparison."""
        self.differences: dict[tuple[str, str, str], Tally] = defaultdict(Tally)
        self.writers: dict[tuple[str, str], Tally] = defaultdict(Tally)

    def add(self, case: Case, claim: Claim, context: Context, lookup: Lookup) -> None:
        """Use equal prompts for each secondary control and retain all misses."""
        comparisons = {k: case.replies[k] for k in ("common", "ranked", "near")}
        if claim.x != lookup.ids.get(case.row.x.casefold(), 0) or (
            lookup.names[claim.common],
            lookup.names[claim.ranked],
            lookup.names[claim.near],
        ) != tuple(comparisons.values()):
            raise ValueError("Original decision changed")
        keep = lookup.names[claim.retained]
        groups = list(slices(case, context))
        for name, baseline in comparisons.items():
            if bool(keep) != bool(baseline):
                raise ValueError("Different abstentions")
            for group in groups:
                self.writers[(group, name)].add(case.row, keep, baseline)
        if not claim.changed:
            return
        if claim.total >= 2:
            groups.append("repeatable")
            if claim.other_total <= 2 * claim.total:
                groups.append("balanced")
        for (matches, pages), group in product(cells(claim), groups):
            self.differences[(group, matches, pages)].add(
                case.row, comparisons["ranked"], comparisons["common"]
            )

    def results(self) -> Iterator[str]:
        """Count disagreements first, secondary comparisons on all prompts separately."""
        header = (
            "n pages terms issued correct control_correct changed gain loss neither "
            "pages_up pages_down terms_up terms_down without_best10 without_worst10"
        )
        yield f"group matches articles {header}"
        for (group, matches, pages), t in sorted(self.differences.items()):
            if t.changed != t.n:
                raise ValueError("An agreeing decision entered the primary comparison")
            yield f"{group} {matches} {pages} {amounts(t)}"
        yield f"group retained_vs {header}"
        for (group, name), t in sorted(self.writers.items()):
            yield f"{group} {name} {amounts(t)}"


def outcome(case: Case) -> int:
    """Count ranked alone correct, neither, or common alone correct."""
    actual = case.row.y.casefold()
    return int(case.replies["ranked"] == actual) - int(case.replies["common"] == actual)


def contrast(name: str, pairs: list[tuple[int, int]], held: list[Case]) -> str:
    """Compare the change in success for the paired contexts."""
    results = Counter[tuple[int, int]]()
    pages: set[int] = set()
    terms: Counter[str] = Counter()
    for i, j in pairs:
        a, b = held[i], held[j]
        if (
            any(p in pages for p in (a.row.page, b.row.page))
            or a.row.page == b.row.page
        ):
            raise ValueError("A paired page was reused")
        pages.update((a.row.page, b.row.page))
        if a.row.x.casefold() != b.row.x.casefold():
            raise ValueError("Different source spellings")
        u, v = outcome(a), outcome(b)
        results[(u, v)] += 1
        terms[a.row.x.casefold()] += v - u
    if name == "unique" and len(terms) != len(pairs):
        raise ValueError("An origin was reused")
    columns = [
        len(pairs),
        len(terms),
        *(results[(a, b)] for a, b in product((-1, 0, 1), repeat=2)),
        sum(v for (i, j), v in results.items() if j > i),
        sum(v for (i, j), v in results.items() if j == i),
        sum(v for (i, j), v in results.items() if j < i),
        sum(t > 0 for t in terms.values()),
        sum(t < 0 for t in terms.values()),
        terms.total(),
    ]
    return name + " " + " ".join(map(str, columns))


def paired(split: str, rows: list[Claim], held: list[Case]) -> Iterator[str]:
    """Check the frozen pairs against the deterministic draw before scoring."""
    names = {k: [] for k in DRAWS}
    with (DIR / f"{split}.matched").open(encoding="ascii") as f:
        for line in f:
            name, i, j = line.split()
            names[name].append((int(i), int(j)))
    yield "draw pairs terms LL LN LW NL NN NW WL WN WW up tie down terms_up terms_down net"
    pages = [c.row.page for c in held]
    for label, items in names.items():
        if items != list(draw(rows, pages, unique=label == "unique")):
            raise ValueError("Pair manifest mismatch")
        yield contrast(label, items, held)


def report(split: str) -> str:
    """Verify all forecast addresses before returning the result tables."""
    lookup = Lookup()
    rows = list(claims(split))
    held = list(cases(DATA / split, lookup))
    context = Context(split)
    totals = Measures()
    for row, item in zip(rows, held, strict=True):
        totals.add(item, row, context, lookup)
    return "\n".join((*totals.results(), *paired(split, rows, held))) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    arg = parser.parse_args()
    (DIR / f"{arg.split}.txt").write_text(report(arg.split), encoding="ascii")
