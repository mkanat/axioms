"""Test restoring Literal with a previous opening but no complete short form."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.initials.discover import WORK
from ai.training.initials.inventory import following, omissions
from ai.training.initials.provenance.audit import read
from ai.training.initials.provenance.tally import OUT, projected
from ai.training.initials.score import Comparison, records
from ai.training.initials.write import load

if TYPE_CHECKING:
    from ai.training.initials.provenance.audit import Results
    from ai.training.initials.provenance.tally import Label
    from ai.training.initials.score import Outputs

CONDITIONS = ("exception", "missing", "seen")
WRITERS = {"prefer": "#prefer", "revised": "#use"}
LENGTHS = (("pair", 2), ("z", 1))


def conditions(guess: Label | None, table: Results) -> tuple[str, ...]:
    """Use the spelling proposed from the visible interval for both output lengths."""
    if guess is None:
        return ()
    _, _, prefix, pair = guess.queries()
    seen = table[prefix].folded.n
    complete = table[pair].folded.n
    if complete > seen:
        raise ValueError("Subsequence counts inconsistent")
    if complete:
        return ("seen",)
    return CONDITIONS if seen else ("missing",)


def choose(
    outputs: Outputs, mode: str, writer: str, rules: tuple[str, ...]
) -> tuple[str, dict[str, str]]:
    """Return the frozen output, then only the alternatives that apply."""
    original = outputs[f"{mode}.{writer}"]
    if not rules or outputs[f"{mode}.{WRITERS[writer]}"] != "1":
        return original, {}
    return original, dict.fromkeys(rules, outputs[mode + ".literal"])


def inventory(split: str) -> Results:
    """Use the query file as a cache of training counts, without loading answers."""
    base = OUT / split
    with base.with_suffix(".keys").open(encoding="utf-8") as keys:
        terms = [tuple(line.split()[1:]) for line in keys]
    return read(base, terms)


def report(split: str) -> None:
    """Score all openings, including pages where none of the conditions holds."""
    table = inventory(split)
    masks = load(WORK / "revised.mask", None)
    skip = omissions()
    trials = 0
    active: Counter[tuple[str, str]] = Counter()
    hits: Counter[str] = Counter()
    results = {
        (mode + "." + name, rule): Comparison()
        for mode, _ in LENGTHS
        for name in WRITERS
        for rule in CONDITIONS
    }
    for row in records(split):
        trials += 1
        rules = conditions(projected(row, masks, skip), table)
        for mode, k in LENGTHS:
            for writer in WRITERS:
                method = mode + "." + writer
                original, alternatives = choose(row.outputs, mode, writer, rules)
                truth = following(row.example.later, k)
                hits[method] += original == truth
                for rule in CONDITIONS:
                    key = (method, rule)
                    active[key] += rule in alternatives
                    results[key].add(
                        row.location.page,
                        alternatives.get(rule, original),
                        original,
                        truth,
                    )
    print(
        "writer rule n triggered before after changed gain loss net pages+ tie pages- omit_min omit_max".replace(
            " ", "\t"
        )
    )
    for (method, rule), comparison in results.items():
        values = comparison.totals()
        before = hits[method]
        print(
            method,
            rule,
            trials,
            active[(method, rule)],
            before,
            before + values[3],
            *values,
            sep="\t",
        )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=("dev", "test"), default="dev")
    report(cli.parse_args().split)
