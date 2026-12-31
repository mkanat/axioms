"""Separate forced selections from genuine choices in the exact-count control."""

from __future__ import annotations

from fractions import Fraction
from typing import TYPE_CHECKING

from ai.training.bridges.compare import edge
from ai.training.bridges.propose import apart
from ai.training.bridges.select.fresh import fifth, sources
from ai.training.bridges.select.predict import load
from ai.training.bridges.select.readers import ratings, review
from ai.training.bridges.select.score import comparisons
from ai.training.bridges.sets import read

if TYPE_CHECKING:
    from ai.training.bridges.select.predict import Prediction


def approvals() -> dict[Prediction, bool]:
    """Check the masked displays and retain the four-reader result of each exchange."""
    groups = read()
    passages = sources()
    edits = [
        (pair, edit)
        for pair, use in passages.items()
        for edit in use.edits(groups[pair.group].words)
    ]
    items = [edit for _, edit in edits]
    initial = ratings(items, "initial")
    strict = ratings(review(items, initial), "review")
    result = {}
    for pair, edit in edits:
        if edge(*edit.edge) == (pair.i, pair.j):
            label = edit.label()
            result[pair] = initial[label] == ("S", "S") and strict[label] == ("S", "S")
    if result.keys() != passages.keys():
        raise ValueError("Missing proposed exchange")
    return result


def report(scores: dict[Prediction, bool], leaders: set[Prediction]) -> None:
    """Partition eligible pairs by their inclusion probability in the matched draw."""
    rows = list(scores)
    chosen = [p for p in rows if p in leaders]
    weights = comparisons(rows, chosen)["strata"]
    print("quota counts eligible approvals selected selected_approvals expected")
    for label in ("all", "full", "partial", "zero"):
        group = {}
        for pair, weight in zip(rows, weights, strict=True):
            quota = "full" if weight == 1 else "partial" if weight else "zero"
            if label in {"all", quota}:
                group[pair] = weight
        kept = group.keys() & leaders
        if sum(group.values()) != len(kept):
            raise ValueError("The matched draw changed the number selected")
        expected = sum((w for p, w in group.items() if scores[p]), Fraction())
        print(
            label,
            len({p.narrow for p in group}),
            len(group),
            sum(scores[p] for p in group),
            len(kept),
            sum(scores[p] for p in kept),
            f"{float(expected):.2f}",
        )


def main() -> None:
    """Keep the original fifth fixed while matching each panel separately."""
    shares = fifth(load())
    if any(w.denominator != 1 for w in shares.values()):
        raise ValueError("The original fifth must have no cutoff tie")
    leaders = {p for p, w in shares.items() if w}
    separated = {i for i, g in enumerate(read()) if apart(g)}
    scores = approvals()
    print("All groups")
    report(scores, leaders)
    print("Spelling-separated groups")
    report({p: ok for p, ok in scores.items() if p.group in separated}, leaders)


if __name__ == "__main__":
    main()
