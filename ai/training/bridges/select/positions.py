"""Check new adjacencies in C after all decisions and readings are fixed."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.compare import Experiment
from ai.training.bridges.propose import apart, offers
from ai.training.bridges.select.score import comparisons, evaluate, portion
from ai.training.bridges.sets import read

if TYPE_CHECKING:
    from ai.training.bridges.select.predict import Prediction
    from ai.training.bridges.select.score import Case, Outcome


class Placement(NamedTuple):
    """Hold one donor, sign and position fixed while changing the recipient."""

    pair: Prediction
    donor: int
    sign: int
    hit: int
    other: int
    reverse: int
    reading: Outcome | None


def placements(a: list[Case], b: list[Case], sources: Experiment) -> list[Placement]:
    """Validate all A and B exclusions before counting later appearances."""
    panel = read()
    chosen = {(d.pair.group, i): d.pair for d in a for i in (d.pair.i, d.pair.j)}
    judgments = {(d.pair.group, d.pair.first): d.result for d in b}
    result = []
    for item in offers("main"):
        key = item.group, item.donor
        pair = chosen[key]
        group = panel[item.group]
        found = sources.verify(group, item)
        counts = found.counts("twice")
        hit = counts[group.winner]
        reverse = found.counts("reverse")[group.winner]
        reading = judgments.get((item.group, item.first)) if item.sign == 1 else None
        if reading and (item.donor != pair.donor or item.first != pair.first):
            raise ValueError("Wrong B display")
        result.append(
            Placement(
                pair, item.donor, item.sign, hit, sum(counts) - hit, reverse, reading
            )
        )
    if sum(r.reading is not None for r in result) != len(judgments):
        raise ValueError("Missed a B display")
    return result


def report(rows: list[Placement]) -> None:
    """Report both counts and rates, including the cost in forfeited hits."""
    print(
        "rule groups donors offers %coverage hits %precision %recall other_hits reversed exact_B both_BC"
    )
    for mode in rows[0].pair.gates():
        kept = [d for d in rows if d.pair.gates()[mode]]
        count = len(kept)
        hits = sum(d.hit for d in kept)
        print(
            mode,
            len({d.pair.group for d in kept}),
            len({(d.pair.group, d.donor) for d in kept}),
            count,
            portion(count, len(rows)),
            hits,
            portion(hits, count),
            portion(hits, sum(d.hit for d in rows)),
            sum(d.other for d in kept) / 2,
            sum(d.reverse for d in kept),
            sum(d.reading.exact for d in kept if d.reading),
            sum(d.reading.exact * d.hit for d in kept if d.reading),
        )


def budgets(rows: list[Placement]) -> None:
    """Reallocate the same number of offers by each pre-existing comparison."""
    pairs = [d.pair for d in rows]
    print("rule offers hits", *pairs[0].controls(), "strata")
    for mode in ("A", "A+B", "majority"):
        kept = [d for d in rows if d.pair.gates()[mode]]
        weights = comparisons(pairs, [d.pair for d in kept])
        print(
            mode,
            len(kept),
            sum(d.hit for d in kept),
            *(
                round(float(sum(w * d.hit for w, d in zip(ws, rows, strict=True))), 2)
                for ws in weights.values()
            ),
        )


def main() -> None:
    """Read the C confirmations only after loading the frozen comparisons."""
    a, b = evaluate()
    data = placements(a, b, Experiment.open())
    separated = {i for i, g in enumerate(read()) if apart(g)}
    for screen, subset in (
        ("all", data),
        ("apart", [d for d in data if d.pair.group in separated]),
    ):
        for label, rows in (
            ("+1", [d for d in subset if d.sign == 1]),
            ("-1", [d for d in subset if d.sign == -1]),
            ("display", [d for d in subset if d.reading]),
        ):
            print(screen, label)
            report(rows)
            budgets(rows)


if __name__ == "__main__":
    main()
