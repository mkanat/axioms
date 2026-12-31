"""After scoring, distinguish absent candidates from choices among candidates."""

from __future__ import annotations

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.facts.contrast.run import OUT, SOURCES, Screen, role
from ai.training.facts.contrast.score import Case, cases, tally
from ai.training.facts.encyclopedia import WORK, segments
from ai.training.facts.run import CONTRAST, TEMPLATE, Evidence, winners

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.facts.run import Relation, Scores


class Selection(NamedTuple):
    """Keep only an eligibility flag and winning names for each method."""

    eligible: dict[str, bool]
    winners: dict[str, list[str]]


def inspect(scores: dict[str, Scores], totals: dict[str, int], y: str) -> Selection:
    """Check each part of the rule for adding evidence from cue positions."""
    transfer = scores["transfer"]
    scaled = {w: v / (1 + totals[w]) for w, v in transfer.items()}
    tests = {"presence": scores["presence"], "transfer": transfer, "scaled": scaled}
    for method in ("role", "separate"):
        support = scores[method]
        tests[method + "/any"] = {w: transfer[w] for w in support}
        tests[method + "/scaled"] = {w: scaled[w] for w in support}
        tests[method] = support
    return Selection(
        {k: y in choices for k, choices in tests.items()},
        {k: winners(choices) for k, choices in tests.items()},
    )


def check(
    table: Screen, rows: list[Case], relation: Relation, *, second: bool, mixed: bool
) -> Iterator[Selection]:
    """Validate winners before using the exact answer to inspect the candidate set."""
    names = [trial.place.name for trial in rows]
    results = table.predict(names, relation, None)
    for (name, scores), trial in zip(results, rows, strict=True):
        if name != trial.place.name:
            raise ValueError("Changed subject order")
        for method in ("presence", "transfer", "role", "separate"):
            if mixed and method == "separate":
                continue
            if winners(scores[method]) != trial.choices[method][int(second)]:
                raise ValueError(f"Could not reproduce {method} on {name}")
        y = trial.largest if second else trial.capital
        yield inspect(scores, table.data.totals, y)


def report(
    table: Screen, rows: list[Case], first: Relation, second: Relation, *, mixed: bool
) -> None:
    """Count eligible references on each side, and both in the same pair."""
    cap = list(check(table, rows, first, second=False, mixed=mixed))
    big = list(check(table, rows, second, second=True, mixed=mixed))
    trials = [
        Case(
            r.place,
            r.capital,
            r.largest,
            {k: (a.winners[k], b.winners[k]) for k in a.winners},
        )
        for r, a, b in zip(rows, cap, big, strict=True)
    ]
    print("rule | eligible capital, largest, both | exact capital, largest, both")
    for k in trials[0].choices:
        a = [c.eligible[k] for c in cap]
        b = [c.eligible[k] for c in big]
        both = [x and y for x, y in zip(a, b, strict=True)]
        result = tally(trials, k)
        print(
            k,
            sum(a),
            sum(b),
            sum(both),
            *(result[m] for m in ("capital", "largest", "both")),
        )
        if k in {"presence", "transfer", "role", "separate"}:
            print(
                "missing",
                [
                    (r.place.name, x, y)
                    for r, x, y in zip(rows, a, b, strict=True)
                    if not (x and y)
                ],
            )


def screens(
    articles: Iterable[str], subjects: set[str], cues: set[str]
) -> tuple[Evidence, Evidence]:
    """Vary the test for whether a role witness names the place."""
    local = Evidence()
    possessive = Evidence()
    patterns = {
        x: tuple(
            " " + x.casefold() + suffix + " "
            for suffix in ("", "'s", "\u2019s", "'", "\u2019")
        )
        for x in subjects
    }
    for text in articles:
        words = text.casefold().split()
        if cues.isdisjoint(words):
            continue
        for line in segments(text):
            if not cues.isdisjoint(line.casefold().split()):
                local.collect([line], subjects, cues)
        row = " " + " ".join(words) + " "
        present = {x for x, forms in patterns.items() if any(s in row for s in forms)}
        role(possessive, text, cues, present)
    return local, possessive


def audit(source: str, *, article: bool) -> None:
    """Use the original projection. Then change just one rule for separation."""
    rows = cases(source, article=article)
    names = [r.place.name for r in rows]
    with TemporaryDirectory(dir=OUT) as folder:
        table = Screen(
            WORK.parent / source / "train.txt", Path(folder), set(names), ends=True
        )
        [first], [second] = table.discover([TEMPLATE, CONTRAST], [names])
        if article:
            table.blocked = {first.cue, second.cue}
        table.gather([first, second])
        report(table, rows, first, second, mixed=False)
        if article and table.blocked:
            local, possessive = screens(table.articles(), table.subjects, table.blocked)
            print("Hold transfer to articles lacking both cues.")
            for description, replacement in (
                ("Allow X in other segments of a role article.", local),
                (
                    "Also exclude X with a possessive anywhere in a role article.",
                    possessive,
                ),
            ):
                print(description)
                table.data.roles = replacement.roles
                report(table, rows, first, second, mixed=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="structured")
    parser.add_argument("--article", action="store_true")
    args = parser.parse_args()
    audit(args.source, article=args.article)
