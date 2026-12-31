"""Check exact agreement at every prefix from a deterministic writer's sealed decisions.

Up to the first miss, the words written so far make precisely the next observed prefix.
A miss ends all longer exact matches. A matched End completes every longer comparison.
Separately generated paths provide a direct check of this identity.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.interval_end.open.write import RULES

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.interval_end.open.score import Case
    from ai.training.interval_end.population import Document


class Hits(NamedTuple):
    """One bit per rule, with the lowest bit reserved for Local."""

    one: int
    two: int
    three: int
    six: int


ALL = (1 << len(RULES)) - 1
STEPS = (1, 2, 3, 6)


def mask(q: Case) -> int:
    """Pack each rule's independent first-token agreement into a bit."""
    if not q.answers:
        return ALL if q.local == q.target else 0
    return sum(1 << i for i, name in enumerate(RULES) if q.answers[name] == q.target)


def through(tokens: list[int]) -> Iterator[Hits]:
    """Intersect answers only within the same paragraph. The last entry scores End."""
    padded = [*tokens, ALL, ALL, ALL, ALL, ALL]
    for i, one in enumerate(tokens):
        two = one & padded[i + 1]
        three = two & padded[i + 2]
        yield Hits(
            one, two, three, three & padded[i + 3] & padded[i + 4] & padded[i + 5]
        )


def chained(data: Iterator[Case]) -> Iterator[tuple[Case, Hits]]:
    """Read the ledger up to a paragraph boundary before testing consecutive hits."""
    for _, chunk in groupby(data, key=lambda q: q.row):
        row = list(chunk)
        if row[-1].target != 0 or row[-1].p != len(row) + 3:
            raise ValueError("Missing paragraph boundary")
        yield from zip(row, through([mask(q) for q in row]), strict=True)


def verify(runs: dict[str, list[int]], ref: list[int], steps: Hits) -> None:
    """Check all four horizons using generated tokens rather than prior decisions."""
    for i, name in enumerate(RULES):
        issued = runs[name]
        for k, hits in zip(STEPS, steps, strict=True):
            if bool(hits & (1 << i)) != (issued[:k] == ref[:k]):
                raise ValueError("Generated prefix and chained decisions disagree")


class Census:
    """Aggregate both absolute and paired effects, including all unaltered prompts."""

    def __init__(self) -> None:
        """Count the few different patterns of exact agreement."""
        self.counts: dict[str, Counter[Hits]] = defaultdict(Counter)

    def add(self, doc: Document, q: Case, steps: Hits) -> None:
        """Keep marks, unknown spellings and the central portions of books visible."""
        c = self.counts
        c["all"][steps] += 1
        c[q.kind][steps] += 1
        if q.kind == "word":
            c[doc.name][steps] += 1
        if q.p + 6 <= len(doc.rows[q.row]):
            c["all/full"][steps] += 1
            c[q.kind + "/full"][steps] += 1
            if len(doc.rows) <= 10 * q.row < 9 * len(doc.rows):
                c["all/middle"][steps] += 1
                c[q.kind + "/middle"][steps] += 1

    def save(self, folder: Path) -> None:
        """Count advances and losses relative to Local at each horizon."""
        with (folder / "complete.tsv").open("w", encoding="utf-8") as f:
            print(
                "group",
                "rule",
                "n",
                "one",
                "two",
                "three",
                "six",
                "gain2",
                "loss2",
                "gain3",
                "loss3",
                "gain6",
                "loss6",
                sep="\t",
                file=f,
            )
            for label, group in sorted(self.counts.items()):
                for i, name in enumerate(RULES):
                    print(
                        label,
                        name,
                        group.total(),
                        *compare(group, 1 << i),
                        sep="\t",
                        file=f,
                    )


def compare(group: Counter[Hits], bit: int) -> list[int]:
    """Compare one rule with the shared integer encoding of Local."""
    hits = [0] * 4
    changes = [0] * 6
    for row, n in group.items():
        for k, m in enumerate(row):
            if m & bit:
                hits[k] += n
                if k and not m & 1:
                    changes[2 * (k - 1)] += n
            elif k and m & 1:
                changes[2 * (k - 1) + 1] += n
    return hits + changes
