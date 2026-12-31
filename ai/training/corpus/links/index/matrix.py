"""Read the six Masses in the paper from the same signed columns both ways."""

from __future__ import annotations

from collections import Counter
from itertools import product

MASSES = ("low", "cold", "wooden", "wall", "water", "fence")
DISTANCES = {"jumped": (3, 4), "the": (1, 2), ".": (-2, -1)}
type Cells = Counter[tuple[str, str, int]]
type Key = tuple[str, int, int]


class Matrix:
    """Retain the six printed columns and check each from the opposite origin."""

    def __init__(self) -> None:
        """Keep frequencies, so one and many observations remain distinguishable."""
        self.cells: Cells = Counter()
        self.reverse: Cells = Counter()
        self.shared: Counter[Key] = Counter()
        self.strings: dict[Key, set[tuple[str, ...]]] = {}

    def observe(self, row: list[str]) -> None:
        """Read relative positions in a unit selected for containing jumped."""
        first = row.index("jumped")
        for j, origin in enumerate(row):
            if origin == "the" and j < first:
                continue
            for d in DISTANCES.get(origin, ()):
                i = j + d
                if 0 <= i < len(row) and row[i] in MASSES:
                    self.cells[(row[i], origin, d)] += 1

        # Recompute from the other side of every pair. For a joint observation
        # the same 'the' must follow the same 'jumped' by exactly two places.
        for i, word in enumerate(row):
            if word not in MASSES:
                continue
            for origin, distances in DISTANCES.items():
                for d in distances:
                    j = i - d
                    if (
                        0 <= j < len(row)
                        and row[j] == origin
                        and (origin != "the" or j > first)
                    ):
                        self.reverse[(origin, word, -d)] += 1
            for a, b in product(DISTANCES["jumped"], DISTANCES["."]):
                if (
                    i >= a
                    and row[i - a] == "jumped"
                    and row[i - a + 2] == "the"
                    and i - b < len(row)
                    and row[i - b] == "."
                ):
                    key = (word, a, b)
                    self.shared[key] += 1
                    self.strings.setdefault(key, set()).add(
                        tuple(row[i - a : i - b + 1])
                    )

    def report(self) -> None:
        """Print independent counts and four joint counts per spelling."""
        if self.cells != Counter(
            {(w, origin, -d): n for (origin, w, d), n in self.reverse.items()}
        ):
            raise ValueError("Reciprocal pairs disagree")
        columns = [(o, d) for o in DISTANCES for d in DISTANCES[o]]
        joint = list(product(DISTANCES["jumped"], DISTANCES["."]))
        print("Mass", *(f"{o}({d:+})" for o, d in columns))
        for w in MASSES:
            print(w, *(self.cells[(w, o, d)] for o, d in columns))
        print("Joined via jumped _ the", *(f"{a:+}/{b:+}" for a, b in joint))
        for w in MASSES:
            print(w, *(self.shared[(w, a, b)] for a, b in joint))
        print("Distinct strings from jumped through the period")
        for w in MASSES:
            print(w, *(len(self.strings.get((w, a, b), ())) for a, b in joint))
