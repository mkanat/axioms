"""Recount the two independent judgments and their conjunction."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.completion.evaluate import key
from ai.training.interiors.display import Match, full, ratings, trials
from ai.training.interiors.study import METHODS

if TYPE_CHECKING:
    from ai.training.interiors.display import Ratings, Record
    from ai.training.interiors.study import Output


def grade(prompt: str, r: Output | None, scores: Ratings) -> int:
    """Give credit only at a level both readers reached."""
    if r is None:
        return 0
    return int(min(scores[key(full(prompt, r))]))


def correspondence(test: Match, labels: Ratings) -> str:
    """Distinguish ties in the writer's outputs from disagreement in the readings."""
    if test.a == test.b:
        return "same"
    x, y = labels[key(test.standard())]
    if x != y:
        return "split"
    if x == "?":
        return "abstain"
    if x == test.correct():
        return "right"
    return "wrong"


def echo(test: Match) -> bool:
    """Look for the first four letters of either changed word in either output."""
    cues = set(test.x.casefold().split()) ^ set(test.y.casefold().split())
    ends = (test.a + " " + test.b).casefold().split()
    return any(y.startswith(x[:4]) for x in cues for y in ends)


def count(
    method: str,
    data: list[tuple[str, Record]],
    scores: Ratings,
    labels: Ratings,
    *,
    examples: bool = False,
) -> Counter[str]:
    """Count all 80 sentences and all 40 pairs."""
    total: Counter[str] = Counter()
    for (p, left), (q, right) in zip(data[::2], data[1::2], strict=True):
        both = True
        for prompt, d in ((p, left), (q, right)):
            r = d.get(method)
            level = grade(prompt, r, scores)
            both = both and level == 2
            total["attempted"] += 1
            total["answered"] += r is not None
            total["formed"] += level >= 1
            total["natural"] += level == 2
            if r is not None and level == 2 and examples:
                print("natural", full(prompt, r))
        total["pairs"] += 1
        total["two"] += both
        if method not in left or method not in right:
            total["missing"] += 1
            continue
        test = Match(p, q, left[method].body, right[method].body)
        verdict = correspondence(test, labels)
        total[verdict] += 1
        if verdict == "right":
            total["all"] += both
            total["echo"] += echo(test)
            if examples:
                print("matched", test)
    return total


def compare(data: list[tuple[str, Record]], scores: Ratings) -> None:
    """Report paired changes of outcome and score ties including abstentions."""
    for method in METHODS:
        if method == "both":
            continue
        outcomes: Counter[tuple[int, int]] = Counter()
        for p, d in data:
            a, b = (grade(p, d.get(m), scores) for m in ("both", method))
            outcomes[(a, b)] += 1
        print("both vs", method, dict(sorted(outcomes.items())))
        for level in (1, 2):
            wins = sum(n for (a, b), n in outcomes.items() if a >= level > b)
            losses = sum(n for (a, b), n in outcomes.items() if b >= level > a)
            print(f"  at least {level} +{wins} -{losses}")


def report(example: str | None) -> None:
    """Display reader agreement and all three outcomes."""
    data = trials()
    scores = ratings("fluency")
    labels = ratings("matching")
    for votes in (scores, labels):
        print(
            len(votes),
            sum(a == b for a, b in votes.values()),
            dict(sorted(Counter(votes.values()).items())),
        )
    for m in METHODS:
        print(m, dict(count(m, data, scores, labels, examples=m == example)))
    compare(data, scores)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--examples", choices=METHODS)
    report(parser.parse_args().examples)
