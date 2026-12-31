"""Audit confidence and spacing gains, preserving each original trial."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.unspaced_titles.restore import load
from ai.training.unspaced_titles.run import OUT
from ai.training.unspaced_titles.score import letters, predictions

if TYPE_CHECKING:
    from ai.training.unspaced_titles.score import Row, Table


def compare(methods: Table, answers: Row, record: str) -> None:
    """Include novel names and only count a space hit after a complete letter match."""
    title, seen, repeated = record.rstrip("\n").split("\t")
    target = letters(title)
    prior = bool(target) and answers["raw"] == title
    for method, name in answers.items():
        right = bool(target) and letters(name) == target
        exact = right and name == title
        counts = methods[method]
        counts["n"] += 1
        counts["answered"] += bool(name)
        counts["letters"] += right
        counts["spaces"] += exact
        counts["changed"] += name != answers["raw"]
        counts["gained"] += exact and not prior
        counts["lost"] += prior and not exact
        counts["new letters"] += right and seen == "0"
        counts["new spaces"] += exact and seen == "0"
        counts["multiple letters"] += right and " " in title
        counts["multiple spaces"] += exact and " " in title
        counts["unrepeated letters"] += right and repeated == "0"
        counts["unrepeated spaces"] += exact and repeated == "0"


def audit(split: str) -> None:
    """Keep proposal-only categories separate from coverage of true titles."""
    methods: Table = defaultdict(Counter)
    confidence: Table = defaultdict(Counter)
    forms = load(OUT / "forms.tsv")
    with (OUT / f"{split}.seen.tsv").open(encoding="ascii") as labels:
        stream = zip(
            predictions(split, "inferred"),
            predictions(split, "bare"),
            predictions(split, "spread"),
            predictions(split, "restore"),
            labels,
            strict=True,
        )
        for initial, bare, varied, answers, record in stream:
            if initial["raw"] != answers["raw"]:
                raise ValueError("Changed underlying letter choice")
            groups = [answers.pop("group")]
            strength = int(answers.pop("strength"))
            label, seen, _ = record.split("\t")
            base = answers["raw"]
            right = bool(label) and letters(base) == letters(label)
            if right and seen == "0" and groups[0] != "none":
                raise ValueError("Training evidence contradicted the novelty check")
            if groups[0] == "varied" and any(
                f.words == base and f.independent for f in forms[letters(base)]
            ):
                groups.append("agrees")
            if groups[-1] in {"none", "agrees"}:
                width = len(letters(base))
                group = next(
                    (str(end) for end in (8, 12, 16, 24) if width <= end), "more"
                )
                groups.append(groups[-1] + " " + group)
            if strength >= 8:
                groups.append("strong ends")
            for key in groups:
                group = confidence[key]
                group["n"] += 1
                group["letters"] += right
                group["spaces"] += right and base == label
                group["reuse"] += right and answers["reuse"] == label
                group["varied"] += right and answers["varied"] == label
                group["combined"] += right and answers["combined"] == label
            answers["bare3"] = bare["chunk3x4"]
            answers["spread raw"] = varied["raw"]
            for method in ("edge", "eight", "raw8", "case", "first", "fixed2"):
                answers[method] = initial[method]
            compare(methods, answers, record)
    for groups in (methods, confidence):
        header = list(next(iter(groups.values())))
        print("name", *header, sep="\t")
        for key, counts in groups.items():
            print(key, *(counts[k] for k in header), sep="\t")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    audit(parser.parse_args().split)
