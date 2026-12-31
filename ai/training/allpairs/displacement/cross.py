"""Exploratory decomposition of choosing where and what to insert."""

from __future__ import annotations

from heapq import heappush, heappushpop

from .discover import OUTPUT, ROOT, RULES
from .score import outcomes, reference


def cross() -> None:
    """Cross each ranking with all seven insertion rules on that ranking."""
    heaps: list[list[tuple[float, float, int, list[bool]]]] = [[] for _ in RULES]
    observed = reference(ROOT / "test.txt")
    with OUTPUT.open(encoding="utf-8") as source:
        for num, line in enumerate(source):
            a, b, count, *fields = line.rstrip().split("\t")
            answers = list(outcomes((a, b), count, fields, observed.get((a, b), set())))
            exact = [r.exact for _, _, r in answers]
            for heap, (value, direct, _) in zip(heaps, answers, strict=True):
                item = value, direct, -num, exact
                if len(heap) < 10000:
                    heappush(heap, item)
                else:
                    heappushpop(heap, item)
    print("ranking", *RULES)
    for name, heap in zip(RULES, heaps, strict=True):
        print(
            name,
            *(sum(column) for column in zip(*(item[-1] for item in heap), strict=True)),
        )


if __name__ == "__main__":
    cross()
