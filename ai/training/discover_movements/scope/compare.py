"""Predict both endings after an identical starting phrase."""

from __future__ import annotations

from collections import Counter
from itertools import batched
from typing import TYPE_CHECKING, NamedTuple

from ai.training.discover_movements.concordance import distant
from ai.training.discover_movements.scope.derive import Nested
from ai.training.discover_movements.scope.panel import ratings, tasks

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.discover_movements.mine import Words
    from ai.training.discover_movements.scope.panel import Item


class Case(NamedTuple):
    """Separate intended readings from variant or ambiguous ones."""

    item: Item
    votes: tuple[str, str]
    remote: bool
    result: dict[str, Words]

    def order(self, words: Words) -> bool:
        """Check a complete order allowing only the one extra Mass to differ."""
        anchor = self.item.anchor
        want = self.item.intended
        return (
            len(words) == len(want)
            and words[:anchor] == want[:anchor]
            and words[anchor + 1 :] == want[anchor + 1 :]
        )


def summarize(name: str, sample: Sequence[tuple[Case, Case]]) -> None:
    """Distinguish the first application and the second within the same pair."""
    print(name, len(sample), flush=True)
    if not sample:
        return
    for k in sample[0][0].result:
        count = Counter()
        for x, y in sample:
            a = x.result[k]
            b = y.result[k]
            count["stay"] += a == x.item.intended
            count["move"] += b == y.item.intended
            count["both"] += a == x.item.intended and b == y.item.intended
            count["opposite"] += a == x.item.alternative and b == y.item.alternative
            count["order"] += x.order(a) and y.order(b)
        print(name, k, *count.values())


def run(data: list[Item]) -> None:
    """Keep the pairs intact under every reader and geometry screen."""
    w = Nested.collect(t.source for t in data)
    far = distant(row for t in data for row in (t.source, t.intended))
    votes = ratings(data)
    print("agreement", sum(x == y for x, y in votes.values()), Counter(votes.values()))
    for level in ("prefix", "one_less", "none"):
        rows = []
        for t in data:
            shown = (
                t.prefix
                if level == "prefix"
                else t.prefix[:-1]
                if level == "one_less"
                else ()
            )
            rank = w.write(t.source, shown)
            rows.append(
                Case(t, votes[t.uid()], t.source in far and t.intended in far, rank)
            )
            if level == "prefix":
                print(
                    t.uid(),
                    votes[t.uid()],
                    " ".join(k for k, a in rank.items() if a == t.intended),
                )
        grouped = [(x, y) for x, y in batched(rows, 2)]
        summarize(level, grouped)
        if level == "prefix":
            summarize("different", grouped[:24])
            summarize("same", grouped[24:])
            summarize("far", [(x, y) for x, y in grouped if x.remote and y.remote])
            summarize(
                "read", [(x, y) for x, y in grouped if set(x.votes + y.votes) == {"S"}]
            )
            summarize(
                "allowed",
                [(x, y) for x, y in grouped if set(x.votes + y.votes) <= {"S", "E"}],
            )


if __name__ == "__main__":
    run(tasks())
