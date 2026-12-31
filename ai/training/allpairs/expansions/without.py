"""Discover relationships afresh without the largest Tatoeba owner."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.allpairs.expansions.discover import DATA, OUT, rows, witnesses

if TYPE_CHECKING:
    from ai.training.allpairs.expansions.discover import Words


def main() -> None:
    """Keep original line numbers and rebuild frame eligibility."""
    with (DATA / "train.owners").open() as owners:
        items = [
            (line, row, sum(w[0].isalpha() for w in row))
            for line, (row, owner) in enumerate(zip(rows(), owners, strict=True), 1)
            if owner.rstrip() != "CK"
        ]
    print("training rows", len(items))
    uses = Counter(w for _, row, _ in items for w in row)
    i = 0
    direct: dict[Words, Counter[str]] = defaultdict(Counter)
    while items:
        for phrase, unit, _, _ in witnesses(items, i):
            direct[phrase][unit] += 1
        i += 1
        items = [item for item in items if len(item[1]) > i and item[2] >= 4]
    with (OUT / "without.tsv").open("w") as stream:
        for x, counts in direct.items():
            for word, n in counts.items():
                print(" ".join(x), word, n, sep="\t", file=stream)
    with (OUT / "uses.tsv").open("w") as stream:
        for w, n in uses.items():
            print(w, n, sep="\t", file=stream)


if __name__ == "__main__":
    main()
