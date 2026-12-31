"""Check every issued projection against the training inventory and the next text."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.initials.inventory import following
from ai.training.initials.provenance.audit import load
from ai.training.initials.provenance.score import first_absence
from ai.training.initials.provenance.tally import openings

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.provenance.audit import Results
    from ai.training.initials.provenance.tally import Label
    from ai.training.initials.score import Row


def groups(guess: Label, table: Results) -> Iterator[str]:
    """Use only the proposed words, their selected positions and training counts."""
    w, long_name, prefix, pair = (table[q] for q in guess.queries())
    yield "all"
    yield first_absence(long_name.folded.n, prefix.folded.n, pair.folded.n)
    if not pair.folded.n:
        yield "new"
    if not w.exact.n:
        yield "exact_missing_w"
    if not w.folded.n:
        yield "missing_w"
    if not long_name.folded.n:
        yield "known_w_missing_L" if w.folded.n else "joint"
    if not long_name.exact.n and not w.exact.n:
        yield "exact_joint"


def measures(row: Row, ref: Label | None, guess: Label, mode: str) -> dict[str, bool]:
    """Compare controls where the main writer elected to use its projection."""
    choices = row.outputs
    answer = following(row.example.later, 1 if mode == "z" else 2)
    chosen = choices[mode + ".revised"]
    before = choices[mode + ".literal"]
    return {
        "form": ref is not None,
        "changed": chosen != before,
        "literal": before == answer,
        "skip": choices[mode + ".skip"] == answer,
        "equal": choices[mode + ".equal"] == answer,
        "right": chosen == answer,
        "whole": ref == guess,
        "gained": chosen == answer and before != answer,
        "lost": chosen != answer and before == answer,
    }


def report(split: str) -> None:
    """Count activations even when the literal alternative yields the same string."""
    table = load(split)
    totals: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for row, ref, proposal in openings(split):
        if not proposal:
            continue
        tags = tuple(groups(proposal, table))
        for mode in ("z", "pair"):
            if row.outputs[mode + ".#use"] != "1":
                continue
            values = measures(row, ref, proposal, mode)
            selections = [mode]
            if row.outputs[mode + ".#prefer"] == "1":
                selections.append(mode + ".prefer")
            for name in selections:
                for tag in tags:
                    result = totals[(name, tag)]
                    result["n"] += 1
                    for key, f in values.items():
                        result[key] += int(f)
    fields = (
        "n",
        "form",
        "changed",
        "literal",
        "skip",
        "equal",
        "right",
        "whole",
        "gained",
        "lost",
    )
    print("writer", "proposal", *fields, sep="\t")
    for (writer, tag), counts in sorted(totals.items()):
        if (
            counts["gained"] - counts["lost"] != counts["right"] - counts["literal"]
            or counts["whole"] > counts["right"]
        ):
            raise ValueError("Inconsistent gains or positions")
        print(writer, tag, *(counts[key] for key in fields), sep="\t")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=("dev", "test"), default="dev")
    report(cli.parse_args().split)
