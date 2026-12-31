"""Test whether a good pairing transfers the assertion as well as the position."""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING

from ai.training.bridges.compare import Experiment, best, credit, edge, partner
from ai.training.bridges.independent import hits
from ai.training.bridges.propose import apart
from ai.training.bridges.readings import displays, read_grades
from ai.training.bridges.rewrite import readings, sample
from ai.training.bridges.sets import ORDERS

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.bridges.compare import Test
    from ai.training.bridges.readings import Display
    from ai.training.bridges.sets import Link

type Grade = tuple[str, str]
type Decisions = dict[int, dict[Link, Grade]]


def level(votes: Grade) -> int:
    """Use the strictest criterion on which both readings concur."""
    if votes == ("S", "S"):
        return 3
    if set(votes) <= {"C", "S"}:
        return 2
    return int("X" not in votes)


def collect(items: list[Display], name: str, *, show: bool = False) -> Decisions:
    """Read each judgment exactly once."""
    labels = read_grades(items, name)
    result: Decisions = defaultdict(dict)
    for d in items:
        if d.edge in result[d.group]:
            raise ValueError("Repeated item")
        result[d.group][d.edge] = labels[d.label()]
    if show:
        print(name, len(labels), "agreed", sum(x == y for x, y in labels.values()))
        print("marks", dict(sorted(Counter(labels.values()).items())))
    return dict(result)


def methods(t: Test, uses: Decisions) -> Test:
    """Allow independent judgments in A to select the pairing for B."""
    ratings = {e: Fraction(level(m)) for e, m in uses[t.number].items()}
    return t._replace(predictions={**t.predictions, "given": best(ratings)})


def link_counts(
    trials: Sequence[Test], supports: Counter[tuple[int, Link]]
) -> dict[str, Fraction]:
    """Compare each pairing's support in D once per lexical exchange."""
    result: dict[str, Fraction] = defaultdict(Fraction)
    for t in trials:
        counts = [sum((t.number, e) in supports for e in order) for order in ORDERS]
        for name, winners in t.predictions.items():
            result[name] += credit(winners, counts)
    return dict(result)


def grade_list(t: Test, labels: Decisions, *, book: bool) -> list[list[Grade]]:
    """Collect two exchanges in A or the three new readings of one B source."""
    grades = labels.get(t.number, {})
    if not grades:
        return [[], [], []]
    if not book:
        return [[grades[k] for k in order] for order in ORDERS]
    x = next(iter(grades))[0]
    return [[grades[(x, partner(order, x))]] for order in range(3)]


def report(data: list[Test], uses: Decisions, books: Decisions) -> None:
    """Measure semantic and positional outcomes for each comparison."""
    print("sets", len(data), "answered", sum(t.number in books for t in data))
    total: dict[str, list[Fraction]] = {}
    for t in data:
        results = [t.scores()]
        for book, labels in ((False, uses), (True, books)):
            choices = grade_list(t, labels, book=book)
            for limit in (1, 2, 3):
                results.append([sum(level(x) >= limit for x in q) for q in choices])
            results.append([q.count(("O", "O")) for q in choices])
        for method, winning in t.predictions.items():
            if method not in total:
                total[method] = [Fraction() for _ in results]
            for i, c in enumerate(results):
                total[method][i] += credit(winning, c)
    print(
        "selection, placements, A usable / related / same / opposed, B usable / related / same / opposed"
    )
    for method, values in total.items():
        print(method, *[round(float(x), 2) for x in values])


def per_use(data: list[Test], uses: Decisions, books: Decisions) -> None:
    """Condition on the meaning decision for one particular exchange."""
    by_grade: dict[tuple[bool, int], Counter[str]] = defaultdict(Counter)
    for t in data:
        for h, order in enumerate(ORDERS):
            chosen = t.group.winner == h
            for pair in order:
                mark = level(uses[t.number][pair])
                result = by_grade[(chosen, mark)]
                result["pairs"] += 1
                for q in t.later:
                    if q.case.donor in pair:
                        result["proposals"] += 1
                        result["confirmed"] += q.seen[h].books >= 2
                for (i, j), votes in books.get(t.number, {}).items():
                    if edge(i, j) == pair:
                        result["read"] += 1
                        result["usable"] += level(votes) > 0
                        result["same"] += level(votes) == 3
    for k, v in sorted(by_grade.items()):
        print(k, dict(v))


def check(supplement: list[Test]) -> None:
    """Account for ties when the supplied judgment makes no distinction."""
    print("given tie sizes", Counter(len(t.predictions["given"]) for t in supplement))
    for subset in (
        supplement,
        [t for t in supplement if len(t.predictions["given"]) == 1],
    ):
        for method in ("given", "narrow", "neighbors_a", "neighbors_b"):
            print(
                len(subset),
                method,
                round(
                    float(
                        sum(credit(t.predictions[method], t.scores()) for t in subset)
                    ),
                    2,
                ),
            )


def main() -> None:
    """Replay all comparisons with zero contribution for missing displays."""
    uses = collect(list(displays()), "uses", show=True)
    books = collect(readings(sample()), "books", show=True)
    e = Experiment.open()
    data = [methods(t, uses) for t in e.trials("main", 1)]
    report(data, uses, books)
    per_use(data, uses, books)
    check(data)
    for k, counts in hits().items():
        print(
            k,
            "independent",
            {m: round(float(v), 2) for m, v in link_counts(data, counts).items()},
        )
    report([t for t in data if apart(t.group)], uses, books)
    check([methods(t, uses) for t in e.trials("main", -1)])


if __name__ == "__main__":
    main()
