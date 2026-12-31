"""Measure recurrence of whole-row movements across different Collections."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.discover_movements.mine import DATA, OUT, read

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.discover_movements.mine import Aligned, Order, Words


def moved(order: Order) -> set[int]:
    """Mark Collections passing one another, regardless of direction."""
    dest = [i for i in order.after if i]
    result = set()
    for j, k in enumerate(dest):
        for other in dest[j + 1 :]:
            if k > other:
                result.update((k, other))
    return result


def survey(items: Sequence[Aligned], n: int) -> None:
    """Report frequency and variation of the moved Collections separately."""
    groups: dict[Order, list[tuple[Words, ...]]] = defaultdict(list)
    for item in items:
        rule, pieces = item.canonical()
        groups[rule].append(pieces)
    print("Different movements", len(groups), "in", len(items), "pairs")
    totals: Counter[str] = Counter()
    results: list[tuple[int, int, Order]] = []
    for rule, obs in groups.items():
        totals[
            "exchange"
            if rule.remove and rule.add
            else "add"
            if rule.add or rule.remove
            else "pure"
        ] += 1
        if len(obs) < 2:
            continue
        members = moved(rule)
        change = min(len({x[i - 1] for x in obs}) for i in members)
        results.append((len(obs), change, rule))
    print(dict(totals), "repeated", len(results))
    for mode, sort in (
        ("support", sorted(results, key=lambda r: (-r[0], -r[1], r[2]))),
        ("breadth", sorted(results, key=lambda r: (-r[1], -r[0], r[2]))),
    ):
        print("by", mode)
        for count, width, k in sort[:n]:
            print(count, width, k.show())
    print(
        "common changed Mass",
        Counter((r.remove, r.add) for r in groups for _ in groups[r]).most_common(10),
    )


if __name__ == "__main__":
    train = list(read(DATA / "train.txt", OUT / "train.tsv"))
    survey([p for _, _, p in train], 24)
    with (DATA / "train.owners").open(encoding="utf-8") as f:
        owns = [s.strip() for s in f]
    common = Counter(owns).most_common(1)[0][0]
    print("excluding pairs with owner", common)
    survey([p for i, j, p in train if owns[i] != common and owns[j] != common], 12)
