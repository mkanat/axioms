"""Compare the already issued decisions with released short descriptions."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import zip_longest
from typing import TYPE_CHECKING

from ai.training.descriptions.meaning.cycle.choose import (
    CONTESTS,
    RULES,
    directory,
    questions,
    root,
)
from ai.training.descriptions.meaning.prepare import DATA
from ai.training.descriptions.meaning.write.effects import records
from ai.training.descriptions.meaning.write.score import lines, text_table

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.descriptions.meaning.write.effects import Trace
    from ai.training.descriptions.meaning.write.score import Table, Words

REFERENCES = ("keep", "replace", "count", "fraction", "shared", "position", "gap")


def scores(
    initial: Words, other: Words, target: Words, choices: Trace
) -> dict[str, Counter[str]]:
    """Grade switches against each rival decision on the same article."""
    result = {}
    for rule in RULES:
        value = choices[rule]
        if value not in {"I", "R", "B", "N"}:
            raise ValueError("Unissued decision")
        switched = value == "R"
        chosen = other if switched else initial
        c: Counter[str] = Counter()
        c["issued"] += 1
        c["exact"] += chosen == target
        c["first"] += chosen[:1] == target[:1]
        if initial != other:
            c["different"] += 1
            c["initial"] += value == "I"
            c["replacement"] += switched
            c["both"] += value == "B"
            c["neither"] += value == "N"
            c["active_exact"] += chosen == target
            for method in REFERENCES:
                rival = other if choices[method] == "R" else initial
                if rival != chosen:
                    c[method + "_changed"] += 1
                    c[method + "_gain"] += chosen == target
                    c[method + "_loss"] += rival == target
                    c[method + "_first_gain"] += (
                        chosen[:1] == target[:1] and rival[:1] != target[:1]
                    )
                    c[method + "_first_loss"] += (
                        chosen[:1] != target[:1] and rival[:1] == target[:1]
                    )
        result[rule] = c
    return result


def assess(split: str, ratio: int, *, pilot: bool) -> None:
    """Check every output in the original order, including both-pass prompts."""
    base = root(split, ratio, pilot=pilot)
    destination = directory(base)
    refs = (
        ref
        for i, ref in enumerate(lines(DATA / (split + ".clean.txt")))
        if not pilot or i % 10 == 9
    )
    ledger = iter(records(destination / "choices.tsv"))
    observed = {
        (contest, rule): Counter[str]() for contest in CONTESTS for rule in RULES
    }
    n = paired = offered = 0
    for ref, prompt in zip_longest(refs, questions(base, split, pilot=pilot)):
        if ref is None or prompt is None:
            raise ValueError("Mismatched article files")
        page, p, proposals = prompt
        given = bool(proposals["partner"])
        n += 1
        paired += bool(ref and p)
        offered += given
        for contest, (u, v) in CONTESTS.items():
            row = next(ledger)
            if row["contest"] != contest or row["page"] != str(page):
                raise ValueError("Unmatched decisions")
            if not given:
                if row["status"] != "pass" or any(row[k] for k in RULES):
                    raise ValueError("No proposal on this question")
                continue
            if row["status"] != "end" or not p:
                raise ValueError("Unissued reply")
            measures = scores(proposals[u], proposals[v], ref, row)
            if ref:
                for rule, counts in measures.items():
                    observed[(contest, rule)].update(counts)
    if next(ledger, None) is not None:
        raise ValueError("Excess decisions")
    write(destination, observed, n, paired, offered)


def write(
    destination: Path,
    observed: dict[tuple[str, str], Counter[str]],
    n: int,
    paired: int,
    offered: int,
) -> None:
    """Reconcile each pair of tallies before reporting switched answers."""
    summary: Table = []
    comparisons: Table = []
    for (contest, rule), c in observed.items():
        if (
            sum(c[t] for t in ("initial", "replacement", "both", "neither"))
            != c["different"]
        ):
            raise ValueError("Uncounted disagreement")
        summary.append(
            {
                "contest": contest,
                "rule": rule,
                "questions": n,
                "paired": paired,
                "offered": offered,
                **{
                    k: c[k]
                    for k in (
                        "issued",
                        "exact",
                        "first",
                        "different",
                        "initial",
                        "replacement",
                        "both",
                        "neither",
                        "active_exact",
                    )
                },
            }
        )
        for method in REFERENCES:
            if method == rule:
                continue
            other = observed[(contest, method)]
            for key, prefix in (("exact", ""), ("first", "first_")):
                if c[key] - other[key] != (
                    c[method + "_" + prefix + "gain"]
                    - c[method + "_" + prefix + "loss"]
                ):
                    raise ValueError("Paired scores failed to reproduce total changes")
            comparisons.append(
                {
                    "contest": contest,
                    "rule": rule,
                    "rival": method,
                    **{
                        k: c[method + "_" + k]
                        for k in ("changed", "gain", "loss", "first_gain", "first_loss")
                    },
                }
            )
    text_table(destination / "totals.tsv", summary)
    text_table(destination / "paired.tsv", comparisons)


def main() -> None:
    """Measure exact agreement and first words after external release."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--ratio", type=int, required=True)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    assess(args.split, args.ratio, pilot=args.pilot)


if __name__ == "__main__":
    main()
