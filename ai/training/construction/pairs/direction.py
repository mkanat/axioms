"""Factor the direction decision and check its dependence on distance."""

from __future__ import annotations

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations

from ai.training.construction.engine import Evidence
from ai.training.construction.pairs.blind import rows
from ai.training.construction.pairs.panel import WORK, Inventory, corpus_rows

type Example = tuple[str, str, int]


def _by_distance(inventory: Inventory) -> dict[str, list[Example]]:
    familiar = inventory.familiar()
    groups: dict[str, list[Example]] = defaultdict(list)
    for _, _, _, line in corpus_rows("test"):
        tokens = line.split()
        if not 7 <= len(tokens) <= 30 or tokens[-1] not in {".", "?", "!"}:
            continue
        counts = Counter(line.casefold().split())
        indices = [
            (i, w) for i, w in enumerate(tokens) if w in familiar and counts[w] == 1
        ]
        for (i, x), (j, y) in combinations(indices, 2):
            if not inventory.rows[x].isdisjoint(inventory.rows[y]):
                continue
            if not inventory.runs[x].isdisjoint(inventory.runs[y]):
                continue
            group = next(
                label
                for width, label in ((1, "1"), (2, "2"), (5, "3-5"), (30, "6+"))
                if j - i <= width
            )
            groups[group].append((x, y, j - i))
    return groups


def compare() -> None:
    """Check both sides, each side alone and word incidence on the same pairs."""
    groups = _by_distance(Inventory())
    groups["matched"] = [
        (a, b, 1)
        for _, kind, _, _, a, b, *_ in rows(WORK / "panel.tsv")
        if kind == "new"
    ]
    groups["follow"] = [(a, b, 1) for _, _, a, b in rows(WORK / "follow_pool.tsv")]
    evidence = Evidence()

    @lru_cache(maxsize=1024)
    def neighbors(word: str, d: int) -> Counter[str]:
        return Counter(
            row[i + d]
            for row, i in evidence.positions[word]
            if 0 <= i + d < len(row) and row[i + d] != word and row[i + d].isalpha()
        )

    def sides(x: str, y: str, d: int) -> tuple[int, int, int]:
        right, left = neighbors(x, d), neighbors(y, -d)
        product = len(right) * len(left)
        common = right.keys() & left.keys()
        repeated = right.total() * left.total() - sum(
            right[w] * left[w] for w in common
        )
        return product, product - len(common), repeated

    print(
        "group N ratio R-first L-last more-frequent-first p-q supplied-offset repeated changed"
    )
    for group, pairs in sorted(groups.items()):
        totals = [0.0] * 7
        changed = 0
        for x, y, offset in pairs:
            a, c, _ = sides(x, y, 1)
            b, d, _ = sides(y, x, 1)
            comparisons = (
                (a, b),
                (len(neighbors(x, 1)), len(neighbors(y, 1))),
                (len(neighbors(y, -1)), len(neighbors(x, -1))),
                (len(evidence.positions[x]), len(evidence.positions[y])),
                (c, d),
                *zip(sides(x, y, offset)[1:], sides(y, x, offset)[1:], strict=True),
            )
            changed += ((a > b) - (a < b)) != ((c > d) - (c < d))
            for i, (u, v) in enumerate(comparisons):
                totals[i] += (u > v) + 0.5 * (u == v)
        print(group, len(pairs), *totals, changed)


if __name__ == "__main__":
    compare()
