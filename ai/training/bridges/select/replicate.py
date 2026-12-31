"""Score the preregistered held-out passages and repeated exchanges."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.bridges.compare import edge
from ai.training.bridges.meaning import collect
from ai.training.bridges.propose import apart
from ai.training.bridges.readings import displays
from ai.training.bridges.select.fresh import fifth, panels, sources
from ai.training.bridges.select.predict import load
from ai.training.bridges.select.readers import ratings, review
from ai.training.bridges.select.score import (
    Case,
    budgets,
    comparisons,
    evaluate,
    mark,
    report,
)
from ai.training.bridges.sets import read

if TYPE_CHECKING:
    from ai.training.bridges.select.predict import Prediction


def assess() -> list[Case]:
    """Score the assigned recipient and both competitors in the same passage."""
    entries = panels()
    initial = ratings(entries, "initial")
    strict = ratings(review(entries, initial), "review")
    for name, labels in (("initial", initial), ("review", strict)):
        print(
            name, "items", len(labels), "agree", sum(x == y for x, y in labels.values())
        )
    print(
        "initial double S",
        sum(v == ("S", "S") for v in initial.values()),
        "other double S on review",
        sum(v == ("S", "S") and initial[k] != v for k, v in strict.items()),
    )
    groups = read()
    uses = collect(list(displays()), "uses")
    data = []
    for r, passage in sources().items():
        choices = {
            edge(*d.edge): mark(
                uses[d.group][edge(*d.edge)], initial[d.label()], strict.get(d.label())
            )
            for d in passage.edits(groups[r.group].words)
        }
        result = choices.pop((r.i, r.j))
        data.append(Case(r, result, list(choices.values())))
    return data


def selected(
    rows: list[Prediction], leaders: set[Prediction]
) -> dict[str, set[Prediction]]:
    """Define subsets from the frozen panel, independent of passage eligibility."""
    return {
        "fifth": set(rows) & leaders,
        **{
            name: {r for r in rows if r.gates()[name]}
            for name in ("panel", "A", "A+B", "majority")
        },
    }


def admissions(groups: dict[str, set[Prediction]], data: list[Case]) -> None:
    """Count losses, strict approvals and approvals of all alternate partners."""
    print(
        "rule invited eligible usable related S/S O/O exact alternative_sum alternative_count"
    )
    for name, rows in groups.items():
        chosen = [d for d in data if d.pair in rows]
        print(
            name,
            len(rows),
            len(chosen),
            sum(d.result.usable for d in chosen),
            sum(d.result.related for d in chosen),
            sum(d.result.same for d in chosen),
            sum(d.result.opposed for d in chosen),
            sum(d.result.exact for d in chosen),
            sum(o.exact for d in chosen for o in d.others),
            2 * len(chosen),
        )


def paired(
    groups: dict[str, set[Prediction]], data: list[Case], prior: dict[Prediction, int]
) -> None:
    """Check how often the same pair survives both directions on different uses."""
    print("rule invited old_exact eligible neither old_only new_only both")
    for name, group in groups.items():
        old = group.intersection(prior)
        counts = Counter((prior[d.pair], d.result.exact) for d in data if d.pair in old)
        print(
            name,
            len(old),
            sum(prior[p] for p in old),
            counts.total(),
            counts[(0, 0)],
            counts[(1, 0)],
            counts[(0, 1)],
            counts[(1, 1)],
        )


def fixed_controls(
    rows: list[Prediction], leaders: set[Prediction], data: list[Case]
) -> None:
    """Compare the initial budget to the same actual coverage among survivors."""
    scores = {d.pair: d.result.exact for d in data}
    print("ranking initial_slots eligible exact matched_slots matched_exact")
    available = list(scores)
    assigned = comparisons(rows, [r for r in rows if r in leaders])
    matched = comparisons(available, [r for r in available if r in leaders])
    for method, weights in assigned.items():
        counts = dict(zip(rows, weights, strict=True))
        print(
            method,
            sum(weights),
            round(float(sum(counts[r] for r in available)), 2),
            round(float(sum(counts[r] * scores[r] for r in available)), 2),
            sum(matched[method]),
            round(
                float(
                    sum(
                        w * s
                        for w, s in zip(matched[method], scores.values(), strict=True)
                    )
                ),
                2,
            ),
        )


def sensitivity(groups: dict[str, set[Prediction]], data: list[Case]) -> None:
    """Leave each source book out in turn without reranking any decision."""
    books = {p: s.book for p, s in sources().items()}
    docs = sorted(set(books.values()))
    print("leave out one of", len(docs), "books, minimum and maximum strict percentage")
    for name, group in groups.items():
        counts = Counter(books[d.pair] for d in data if d.pair in group)
        hits = Counter(
            books[d.pair] for d in data if d.pair in group and d.result.exact
        )
        remaining = [
            (hits.total() - hits[doc]) / (counts.total() - counts[doc])
            for doc in docs
            if counts.total() > counts[doc]
        ]
        print(
            name,
            len(counts),
            max(counts.values()),
            len(hits),
            f"{min(remaining):.2%}",
            f"{max(remaining):.2%}",
        )


def main() -> None:
    """Report all decisions, spellings apart and prior donor reversals."""
    rows = load()
    shares = fifth(rows)
    if any(w.denominator != 1 for w in shares.values()):
        raise ValueError("A fractional tie would require weighted reporting")
    leaders = {r for r in rows if shares[r]}
    data = assess()
    sensitivity(selected(rows, leaders), data)
    prior = {d.pair: d.result.exact for d in evaluate()[1]}
    separated = {i for i, g in enumerate(read()) if apart(g)}
    for section, panel in (
        ("all", rows),
        ("apart", [r for r in rows if r.group in separated]),
        ("reverse", [r for r in rows if r.displayed()]),
    ):
        groups = selected(panel, leaders)
        cases = [d for d in data if d.pair in groups["panel"]]
        print(section)
        admissions(groups, cases)
        paired(groups, cases, prior)
        fixed_controls(panel, leaders, cases)
        report(cases)
        budgets(cases)


if __name__ == "__main__":
    main()
