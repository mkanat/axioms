"""Score frozen gates on A and B, keeping predictions and outcomes separate."""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.compare import edge
from ai.training.bridges.meaning import collect, level
from ai.training.bridges.propose import apart
from ai.training.bridges.readings import displays
from ai.training.bridges.rewrite import readings, sample
from ai.training.bridges.select.predict import load
from ai.training.bridges.sets import ORDERS, read
from ai.training.bridges.skeptical import select

if TYPE_CHECKING:
    from ai.training.bridges.meaning import Decisions, Grade
    from ai.training.bridges.select.predict import Prediction


class Outcome(NamedTuple):
    """Separate form, relatedness, agreement, opposition and the further reading."""

    usable: int
    related: int
    same: int
    opposed: int
    exact: int
    source: int


class Case(NamedTuple):
    """Keep the gate's input, target outcome and same-use competitors together."""

    pair: Prediction
    result: Outcome
    others: list[Outcome]


def mark(a: Grade, b: Grade | None = None, strict: Grade | None = None) -> Outcome:
    """Both panels require two initial S, and B also requires both skeptics."""
    votes = a if b is None else b
    grade = level(votes)
    if b and grade == 3 and not strict:
        raise ValueError("A double approval lacks skeptical review")
    return Outcome(
        int(grade >= 1),
        int(grade >= 2),
        int(grade == 3),
        int(votes == ("O", "O")),
        int(grade == 3 and (b is None or strict == ("S", "S"))),
        int(level(a) == 3),
    )


def cases(
    rows: list[Prediction], uses: Decisions, books: Decisions, checks: Decisions
) -> tuple[list[Case], list[Case]]:
    """Join one undirected A exchange to at most one directed B display."""
    a = []
    b = []
    for r in rows:
        k = r.group
        pair = (r.i, r.j)
        others = [
            mark(v)
            for e, v in uses[k].items()
            if e != pair and not set(e).isdisjoint(pair)
        ]
        if len(others) != 4:
            raise ValueError("Expected four other edges")
        a.append(Case(r, mark(uses[k][pair]), others))
        if not r.displayed():
            continue
        choices = {
            edge(*e): mark(uses[k][edge(*e)], v, checks.get(k, {}).get(e))
            for e, v in books[k].items()
            if e[0] == r.donor
        }
        if len(choices) != 3:
            raise ValueError("Expected three changes to a single donor")
        result = choices.pop(pair)
        b.append(Case(r, result, list(choices.values())))
    return a, b


def evaluate() -> tuple[list[Case], list[Case]]:
    """Read predictions first, then validate display identities and read judgments."""
    rows = load()
    groups = read()
    expected = [(k, *e) for k, g in enumerate(groups) for e in ORDERS[g.winner]]
    if [(r.group, r.i, r.j) for r in rows] != expected:
        raise ValueError("Predictions do not cover the frozen panel")
    shown = sample()
    sources = {s.cell.group: (s.cell.donor, s.cell.first) for s in shown}
    if any(sources.get(r.group, (-1, -1)) != (r.donor, r.first) for r in rows):
        raise ValueError("Changed book display")
    b = readings(shown)
    return cases(
        rows,
        collect(list(displays()), "uses"),
        collect(b, "books"),
        collect(select(b), "strict"),
    )


def quota(values: list[Fraction], n: int) -> list[Fraction]:
    """Spend exactly n decisions, sharing the final place across ties."""
    if not 0 <= n <= len(values):
        raise ValueError("Invalid budget")
    if not n:
        return [Fraction()] * len(values)
    cut = sorted(values, reverse=True)[n - 1]
    partial = Fraction(n - sum(v > cut for v in values), values.count(cut))
    return [partial if v == cut else Fraction(int(v > cut)) for v in values]


def comparisons(
    rows: list[Prediction], chosen: list[Prediction]
) -> dict[str, list[Fraction]]:
    """Match both the total budget and, separately, the exact narrow counts."""
    controls = [r.controls() for r in rows]
    choices = {
        name: quota([c[name] for c in controls], len(chosen)) for name in controls[0]
    }
    sizes = Counter(r.narrow for r in rows)
    selected = Counter(r.narrow for r in chosen)
    choices["strata"] = [Fraction(selected[r.narrow], sizes[r.narrow]) for r in rows]
    return choices


def portion(a: int, b: int) -> str:
    """Keep absent denominators distinct from zero."""
    return f"{100 * a / b:.2f}" if b else "—"


def report(data: list[Case]) -> None:
    """Print gate coverage, paired alternatives and both-domain approvals."""
    print(
        "rule kept groups %coverage usable related S/S O/O exact %precision %recall other_exact source_S/S both_exact"
    )
    for rule in data[0].pair.gates():
        kept = [d for d in data if d.pair.gates()[rule]]
        count = len(kept)
        exact = sum(d.result.exact for d in kept)
        print(
            rule,
            count,
            len({d.pair.group for d in kept}),
            portion(count, len(data)),
            sum(d.result.usable for d in kept),
            sum(d.result.related for d in kept),
            sum(d.result.same for d in kept),
            sum(d.result.opposed for d in kept),
            exact,
            portion(exact, count),
            portion(exact, sum(d.result.exact for d in data)),
            sum(o.exact for d in kept for o in d.others) / len(data[0].others),
            sum(d.result.source for d in kept),
            sum(d.result.source * d.result.exact for d in kept),
        )


def budgets(data: list[Case]) -> None:
    """Show expected exact approvals at each gate's actual coverage."""
    rows = [d.pair for d in data]
    print("rule kept exact", *rows[0].controls(), "strata")
    for name in rows[0].gates():
        if name == "panel":
            continue
        selected = [d for d in data if d.pair.gates()[name]]
        weights = comparisons(rows, [d.pair for d in selected])
        print(
            name,
            len(selected),
            sum(d.result.exact for d in selected),
            *(
                round(
                    float(
                        sum(w * d.result.exact for w, d in zip(ws, data, strict=True))
                    ),
                    2,
                )
                for ws in weights.values()
            ),
        )


def main() -> None:
    """Repeat the entire comparison after the panel's spelling restriction."""
    separated = {i for i, g in enumerate(read()) if apart(g)}
    for domain, data in zip(("A", "B"), evaluate(), strict=True):
        for screen, rows in (
            ("all", data),
            ("apart", [d for d in data if d.pair.group in separated]),
        ):
            print(domain, screen)
            report(rows)
            budgets(rows)


if __name__ == "__main__":
    main()
