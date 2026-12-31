"""Explain the new true training pairs after the test, using editorial keys only here."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from ai.training.corpus.editions.lookup import DEST
from ai.training.editions.discover.bridges import read
from ai.training.editions.discover.common import OUT, PRIMARY, lines, pair
from ai.training.editions.discover.measure import broad, ids
from ai.training.editions.discover.occurrences import associations
from ai.training.editions.discover.trace import Rule, importance

if TYPE_CHECKING:
    from ai.training.editions.discover.common import Words

TRAIN = OUT / PRIMARY / "train"


@dataclass
class Result:
    """Distinguish the eligibility of the true answer from winning mutual selection."""

    matched: set[int]
    eligible: set[int]

    def change(self, prior: Result, too_few: set[int]) -> tuple[int, ...]:
        """Separate newly possible answers from those that already passed the screen."""
        gains = self.matched - prior.matched
        losses = prior.matched - self.matched
        return (
            len(self.eligible),
            len(self.matched),
            len(gains),
            len(gains - prior.eligible),
            len(gains & too_few),
            len(losses),
            len(losses - self.eligible),
        )


def qualifies(x: Words, y: Words, rule: Rule, common: set[str]) -> bool:
    """Apply the two-distinct-origins requirement to the chosen ordered path."""
    links = [
        (x[i], y[j])
        for i, j in rule.compare(x, y).path
        if x[i] not in common and y[j] not in common
    ]
    return all(len({v[side] for v in links}) >= 2 for side in (0, 1))


def run() -> None:
    """Use the exact training proposals without modifying any observed links."""
    a, b = pair(PRIMARY)
    x, y = (lines(DEST / f"train.{name}.txt", "full", 0) for name in (a, b))
    i, j = ids(x, TRAIN / f"{a}.txt"), ids(y, TRAIN / f"{b}.txt")
    common = broad(a, b)
    too_few = {r for r, s in enumerate(x) if len((set(s) & set(y[r])) - common) < 2}
    weights = importance(x, y)
    prior = Result(set(), set())
    print(
        "stage n too_few_literal eligible matched gains previously_ineligible fewer_than_two_literals losses now_ineligible".replace(
            " ", "\t"
        )
    )
    for stage, method in (("first", "literal"), ("second", "edge"), ("third", "again")):
        pairs = read(TRAIN / f"{method}.words") if method != "literal" else set()
        rule = Rule(method, pairs, *weights)
        eligible = {r for r, s in enumerate(x) if qualifies(s, y[r], rule, common)}
        matched = {
            i[u] for u, v, _ in associations(TRAIN / f"{stage}.rows") if i[u] == j[v]
        }
        if matched - eligible or (stage == "first" and eligible & too_few):
            raise ValueError("Impossible recovery")
        current = Result(matched, eligible)
        print(
            stage,
            len(x),
            len(too_few),
            *current.change(prior, too_few),
            sep="\t",
            flush=True,
        )
        prior = current


if __name__ == "__main__":
    run()
