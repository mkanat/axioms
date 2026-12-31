"""Audit how much of the open continuation effect comes from exact repetition."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from statistics import fmean
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.name_endings.after_name import prompts
from ai.training.name_endings.forms import OUT, SOURCE
from ai.training.name_endings.prompts import MAX_SIZE
from ai.training.name_endings.renew import COMPARISON, agree
from ai.training.name_endings.successor import references

if TYPE_CHECKING:
    from ai.training.name_endings.gaps import Span


def classify(index: Index, left: Span, name: Span, truth: Span) -> list[str]:
    """Test training availability after predictions have been recorded."""
    if truth[-1] == 0:
        return ["end"]
    labels = ["without_end"]
    if index.contains([*left, *name, truth[-1]]):
        labels.append("exact")
    if not index.contains([*left[-3:], *name, truth[-1]]):
        labels.append("no_left_three")
    return labels


def six(
    index: Index,
    left: Span,
    observed: Span,
    options: dict[str, Span],
    totals: dict[str, Counter[str]],
) -> None:
    """Check how much of each six-position continuation already occurred."""
    if len(observed) != MAX_SIZE + 1:
        return
    labels = ["six"]
    if observed[-1] == 0:
        labels.append("six_ending")
    elif not index.contains(observed):
        labels.append("six_new")
    elif not index.contains([*left[-3:], *observed]):
        labels.append("six_seen_without_left")
    else:
        labels.append("six_seen_with_left")
    for label in labels:
        counts = totals[label]
        counts["n"] += 1
        good = {k: v == observed[1:] for k, v in options.items()}
        counts.update(good)
        counts["gain"] += good["other"] and not good["raw"]
        counts["loss"] += good["raw"] and not good["other"]


def statistics(index: Index, split: str, cap: int) -> None:
    """Count gains and losses by distinct target spelling and visible prefix."""
    names: dict[Span, Counter[str]] = defaultdict(Counter)
    totals: dict[str, Counter[str]] = defaultdict(Counter)
    with (OUT / f"{split}-{cap}.new").open(encoding="utf-8") as writes:
        for (name, query), key, row in zip(
            prompts(index, split, cap), references(index, split), writes, strict=True
        ):
            if key.group != "mention":
                continue
            target = tuple(index.encode(key.title))
            width = len(target)
            truth = key.following[:width]
            options = dict(
                zip(
                    COMPARISON,
                    (tuple(map(int, x.split())) for x in row.rstrip("\n").split("\t")),
                    strict=True,
                )
            )
            six(
                index,
                query.earlier,
                (target[0], *key.following[:MAX_SIZE]),
                options,
                totals,
            )
            if width == 1:
                continue
            good = {m: v[:width] == truth for m, v in options.items()}
            bins = classify(index, query.earlier, target, truth)
            if agree(name, options["raw"]):
                bins.append("agree")
                bins.append("correct_name" if target == name else "wrong_name")
            for count in [names[target], *(totals[k] for k in bins)]:
                count["n"] += 1
                count.update(good)
                count["gain"] += good["other"] and not good["raw"]
                count["loss"] += good["raw"] and not good["other"]
    print("group n", *COMPARISON, "gain loss")
    for label, counts in sorted(totals.items()):
        print(label, *(counts[k] for k in ("n", *COMPARISON, "gain", "loss")))
    print(
        "equal title",
        len(names),
        *(
            round(100 * fmean(x[m] / x["n"] for x in names.values()), 3)
            for m in COMPARISON
        ),
    )
    deltas = {k: v["gain"] - v["loss"] for k, v in names.items()}
    print(
        "better",
        sum(n > 0 for n in deltas.values()),
        "worse",
        sum(n < 0 for n in deltas.values()),
    )
    ordered = sorted(deltas, key=deltas.__getitem__)
    for name in [*ordered[:3], *ordered[-3:]]:
        print(
            " ".join(index.words[k] for k in name if k > 0),
            deltas[name],
            names[name]["n"],
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--limit", type=int, default=2048)
    args = parser.parse_args()
    statistics(Index(SOURCE / "index"), args.split, args.limit)
