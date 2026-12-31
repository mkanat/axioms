"""Compare the longer alignments with both partial alternatives on the same rows."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from statistics import median
from typing import TYPE_CHECKING

from ai.training.bridges.further.discover import WORK, local
from ai.training.bridges.further.longer.confirm import records
from ai.training.bridges.further.longer.forecast import trials
from ai.training.bridges.further.longer.reading import items, ratings
from ai.training.bridges.further.longer.rows import PANELS, disjoint, load
from ai.training.bridges.further.report import hits, paired, relation, show
from ai.training.bridges.sets import EDGES, read
from ai.training.bridges.tables import PG, SIGNS
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.bridges.further.longer.rows import Case
    from ai.training.bridges.further.report import Score, Trial
    from ai.training.bridges.sets import Link, Words

type Tests = dict[Case, Trial]


def cohorts(pool: list[Case], roots: list[Words]) -> Iterable[tuple[str, list[Case]]]:
    """Separate paired original words from the other aligned words."""
    for expected in (True, False):
        yield (
            "paired" if expected else "other",
            [g for g in pool if g.frame.proposed(roots) == expected],
        )


def comparison(scores: Iterable[Score]) -> str:
    """Count paired differences against both alternatives, omitting empty tests."""
    rows = list(scores)
    outcomes = Counter()
    for row in rows:
        if row.count:
            n = row.hits[0] - row.hits[1]
            outcomes["wins" if n > 0 else "losses" if n < 0 else "ties"] += 1
    return f"{show(rows)} vs fixed {dict(outcomes)}"


def positions(data: Tests, roots: list[Words]) -> None:
    """Check how often separated passages and longer book counts corroborate use."""
    evidence = records("e100")
    visible = {w for g in data for w in g.words}
    links = local(WORK / "d100.narrow", Index(PG / "index"), visible)
    for name in PANELS:
        for tag, pool in cohorts(load(name), roots):
            tests = [data[g] for g in pool]
            for sign in reversed(SIGNS):
                donors = sum(
                    r.sign == sign and r.rank == 1 for t in tests for r in t.offers
                )
                for policy in ("equal", "all"):
                    rows = (hits(t, evidence, sign, policy) for t in tests)
                    print(name, tag, sign, policy, donors, comparison(rows))
            scores = []
            for t in tests:
                words = t.group.words
                pairs = {
                    (i, j): (min(words[i], words[j]), max(words[i], words[j])) in links
                    for i, j in EDGES
                }
                scores.append(paired(t, pairs))
            print(name, tag, "frames", comparison(scores))


def meaning(data: Tests, roots: list[Words]) -> None:
    """Require both judgments on a concept or exchange, with missing displays zero."""
    table = load("both")
    votes = ratings()
    labels: dict[Case, dict[Link, tuple[str, str]]] = defaultdict(dict)
    lower: dict[Case, dict[Link, tuple[str, str]]] = defaultdict(dict)
    for item in items():
        g = table[item.group]
        grades = votes[item.label()]
        labels[g][item.edge] = grades
        marked = [
            next(w for w in text.split() if w.casefold() == f"[{g.words[i]}]")
            for text, i in zip((item.a, item.b), item.edge, strict=True)
        ]
        if all(w[1].islower() for w in marked):
            lower[g][item.edge] = grades
        if all(r[0] in "SCO" for r in grades):
            print(
                "close", item.group, g.frame.proposed(roots), item.edge, grades, g.words
            )
    for tag, pool in cohorts(table, roots):
        for kind in ("SC", "S", "O", "Y", "SCOU"):
            scores = (relation(data[g], labels[g], kind) for g in pool)
            print(tag, kind, comparison(scores))
        for category, observations, kind in (
            ("visible", labels, "SCOUX"),
            ("lower", lower, "SCOUX"),
            ("lower", lower, "SC"),
        ):
            print(
                tag,
                category,
                kind,
                comparison(relation(data[g], observations[g], kind) for g in pool),
            )


def check(data: Tests, roots: list[Words]) -> None:
    """Inspect sensitivity to the primary orientation and disjoint word choice."""
    pool = load("both-all")
    evidence = records("e100")
    scores = {g: hits(data[g], evidence, 1) for g in pool}
    chosen = [g for g in load("both") if g.frame.proposed(roots)]
    for sign in SIGNS:
        print(
            "old sign",
            sign,
            comparison(scores[g] for g in chosen if g.frame.sign == sign),
        )
    print("overlap", comparison(scores[g] for g in pool if g.frame.proposed(roots)))
    samples = [
        [scores[g] for g in disjoint(pool, seed) if g.frame.proposed(roots)]
        for seed in range(1, 101)
    ]
    for other in (1, 2):
        margin = [
            100
            * sum(t.hits[0] - t.hits[other] for t in sample)
            / sum(t.count for t in sample)
            for sample in samples
        ]
        print(
            "orders",
            other,
            min(margin),
            median(margin),
            max(margin),
            sum(x > 0 for x in margin),
            sum(x == 0 for x in margin),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--positions-only", action="store_true")
    args = parser.parse_args()
    tests = trials()
    origins = read()
    positions(tests, origins)
    if not args.positions_only:
        meaning(tests, origins)
    check(tests, origins)
