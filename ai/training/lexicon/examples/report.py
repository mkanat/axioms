"""Summarize every predetermined contrast over the same head spellings."""

from __future__ import annotations

from collections import defaultdict
from math import sqrt
from statistics import fmean, median, stdev
from typing import TYPE_CHECKING

from ai.training.lexicon.examples.assess import results
from ai.training.lexicon.examples.draw import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import TextIO

    from ai.training.lexicon.examples.assess import Result, Scores, Votes

MATCH = (
    ("signed", "mirror"),
    ("signed", "unsigned"),
    ("signed", "near"),
    ("signed", "rotate"),
    ("signed", "sizes"),
    ("signed", "raw"),
    ("signed", "same"),
    ("signed", "exposure"),
    ("signed", "geometry"),
    ("signed", "early"),
    ("signed", "shared"),
    ("two", "signed"),
    ("every", "signed"),
    ("retain", "signed"),
)
END = (
    ("sum", "own"),
    ("donor", "own"),
    ("sum", "sum_random"),
    ("sum_actual", "sum_other"),
    ("donor_actual", "donor_other"),
    ("sum_actual", "own"),
    ("own", "direct"),
    ("sum", "direct"),
    ("own", "early_own"),
    ("own", "shared_own"),
    ("sum", "early_sum"),
    ("sum", "shared_sum"),
)


def groups(r: Result) -> Iterator[str]:
    """Group questions by source and overlap including the hidden text."""
    k = r.key
    for label in ("all", "screen"):
        if label == "screen" and not k.screen:
            continue
        yield label
        yield label + "_" + k.mode
        if k.mode != "cited" and k.checked:
            yield label + "_templates"
        if k.source == "agree":
            yield label + "_literal"
        if r.support["disjoint"]:
            yield label + "_disjoint"
        if not r.support["observed"]:
            yield label + "_unseen"
        if not r.support["eligible"]:
            yield label + "_outside"
    if k.strict:
        yield "strict"
    if not k.screen:
        yield "flagged"


def percentages(values: list[float]) -> tuple[str, str, str]:
    """Use one result or one paired difference per spelling."""
    v = fmean(values) * 100
    if len(values) == 1:
        return f"{v:.3f}", "NA", "NA"
    d = 196 * stdev(values) / sqrt(len(values))
    return f"{v:.3f}", f"{v - d:.3f}", f"{v + d:.3f}"


def credit(answer: Votes) -> float:
    """Allow half credit at a tied pairing and separately at a tied prediction."""
    return 0.5 + sum(answer) * 0.25


def evaluate(
    group: str,
    task: str,
    items: list[Scores],
    rates: TextIO,
    diffs: TextIO,
) -> None:
    """Record expected counts over tied choices and compare methods on identical offers."""
    if not items:
        return
    values: dict[str, list[float]] = {}
    for rule in items[0]:
        outcomes = [obs[rule] for obs in items]
        counts = [sum(v.count(sign) for v in outcomes) / 2 for sign in (1, 0, -1)]
        scores = values[rule] = list(map(credit, outcomes))
        print(
            group,
            task,
            rule,
            len(items),
            *(f"{n:g}" for n in counts),
            *percentages(scores),
            sep="\t",
            file=rates,
        )
    for a, b in MATCH if task == "match" else END:
        deltas = [u - v for u, v in zip(values[a], values[b], strict=True)]
        counts = [
            sum(v > 0 for v in deltas),
            deltas.count(0),
            sum(v < 0 for v in deltas),
        ]
        print(
            group,
            task,
            a,
            b,
            len(items),
            *counts,
            *percentages(deltas),
            sep="\t",
            file=diffs,
        )


def report(items: list[Result]) -> None:
    """Write plain tables to the ignored work directory for exact comparison."""
    dest = OUT / "reports"
    dest.mkdir(exist_ok=True)
    parts: dict[str, list[Result]] = defaultdict(list)
    for row in items:
        for group in groups(row):
            parts[group].append(row)
    with (
        (dest / "rates.tsv").open("w", encoding="ascii") as rates,
        (dest / "differences.tsv").open("w", encoding="ascii") as diffs,
        (dest / "coverage.tsv").open("w", encoding="ascii") as coverage,
        (dest / "questions.tsv").open("w", encoding="ascii") as counts,
    ):
        print(
            "group task rule n right ties wrong pct lo hi".replace(" ", "\t"),
            file=rates,
        )
        print(
            "group task a b n better equal worse a_minus_b lo hi".replace(" ", "\t"),
            file=diffs,
        )
        print(
            "group positions passages nonempty mean median min max all_four_nonempty".replace(
                " ", "\t"
            ),
            file=coverage,
        )
        print(
            "group n first_assignment continuation first_offer partial agree swapped different".replace(
                " ", "\t"
            ),
            file=counts,
        )
        for group, subset in sorted(parts.items()):
            labels = [x.key for x in subset]
            print(
                group,
                len(labels),
                sum(k.match == 1 for k in labels),
                sum(bool(k.offer) for k in labels),
                sum(k.offer == 1 for k in labels),
                *(
                    sum(k.source == s for k in labels)
                    for s in ("partial", "agree", "swapped", "different")
                ),
                sep="\t",
                file=counts,
            )
            for name in ("slots", "one", "two", "all"):
                amounts = [[r.support[name + str(i)] for i in range(4)] for r in subset]
                uses = [n for values in amounts for n in values]
                print(
                    group,
                    name,
                    len(uses),
                    sum(map(bool, uses)),
                    f"{fmean(uses):.3f}",
                    f"{median(uses):g}",
                    min(uses),
                    max(uses),
                    sum(map(all, amounts)),
                    sep="\t",
                    file=coverage,
                )
            evaluate(group, "match", [r.match for r in subset], rates, diffs)
            evaluate(group, "end", [r.ending for r in subset if r.ending], rates, diffs)


if __name__ == "__main__":
    report(list(results()))
