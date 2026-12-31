"""Keep count totals as integers, sharing credit equally among tied choices."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from math import fsum

from ai.training.lexicon.observations.labels import Marks


def show(n: float) -> str:
    """Round only the reported total."""
    return f"{n:.4f}".rstrip("0").rstrip(".")


@dataclass
class Tally:
    """Group contributions having the same denominator."""

    counts: defaultdict[int, list[int]] = field(
        default_factory=lambda: defaultdict(lambda: [0] * (1 + len(Marks._fields)))
    )

    def add(self, m: Marks, d: int = 1, n: int = 1) -> None:
        """Credit n places shared by d candidates, or the whole observation."""
        if not 0 < n <= d:
            raise ValueError("Invalid weight")
        row = self.counts[d]
        row[0] += n
        for i, x in enumerate(m, 1):
            if x:
                row[i] += n

    def value(self, i: int) -> float:
        """Count an individual column, including the denominator at column zero."""
        return fsum(ns[i] / d for d, ns in self.counts.items())

    def report(self, *key: str | int) -> None:
        """Give all columns in declaration order."""
        print(
            *key,
            *(show(self.value(i)) for i in range(len(Marks._fields) + 1)),
            sep="\t",
        )

    @staticmethod
    def header(*columns: str) -> None:
        """Display field order explicitly."""
        print(*columns, "count", *Marks._fields, sep="\t")
