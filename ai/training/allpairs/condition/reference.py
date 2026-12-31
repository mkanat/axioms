"""Open the matrix literally. Small, uncapped counterpart to the C++ panel."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from typing import TYPE_CHECKING

from .score import Reply

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

type Label = tuple[int, int]
type Origin = tuple[int, int]
type Corpus = list[tuple[int, list[int]]]
type Evidence = tuple[Origin, ...]
type Path = tuple[int, ...]


@dataclass(frozen=True)
class Matrix:
    """Represent an inner matrix by its ordered occurrence IDs in the corpus."""

    rows: Corpus
    evidence: Evidence

    @classmethod
    def top(cls, rows: Corpus) -> Matrix:
        """Start at all alphabetic origins, preserving row and token order."""
        return cls(
            rows,
            tuple(
                (i, j)
                for i, (_, row) in enumerate(rows)
                for j, w in enumerate(row)
                if w > 0
            ),
        )

    def mass(self, origin: Origin) -> int:
        """Return the Mass at an origin."""
        i, j = origin
        return self.rows[i][1][j]

    def holds(self, origin: Origin, clue: Label) -> bool:
        """Locate a clue at its stated signed offset, inside the same row."""
        i, j = origin
        d, w = clue
        row = self.rows[i][1]
        return 0 <= j + d < len(row) and row[j + d] == w

    def __getitem__(self, pair: tuple[Label, Label]) -> Matrix:
        """Open a cell. Recursion depth is independent of the Python call stack."""
        a, b = pair
        return Matrix(
            self.rows,
            tuple(o for o in self.evidence if self.holds(o, a) and self.holds(o, b)),
        )

    def descend(self, clues: Iterable[Label]) -> Matrix:
        """Read the pairs in order and take the final diagonal if needed."""
        child = self
        labels = iter(clues)
        for a in labels:
            child = child[(a, next(labels, a))]
        return child

    def documents(self, group: Evidence) -> int:
        """Count distinct source documents in a set of occurrences."""
        return len({self.rows[i][0] for i, _ in group})

    def masses(self) -> set[int]:
        """Read the set of origin Masses in the cell."""
        return {self.mass(o) for o in self.evidence}

    def states(self, clues: list[Label]) -> dict[Evidence, Path]:
        """Enumerate every nonempty subset. Retain the shortest path per result."""
        paths: dict[Evidence, Path] = {}
        for size in range(1, len(clues) + 1):
            for path in combinations(range(len(clues)), size):
                node = self.descend(clues[i] for i in path)
                if node.evidence:
                    paths.setdefault(node.evidence, path)
        return paths

    def unanimous(
        self, paths: dict[Evidence, Path]
    ) -> Iterator[tuple[int, Path, Evidence, int]]:
        """Order all unanimous answers by sources, length and first occurrence."""
        for e, p in sorted(
            paths.items(),
            key=lambda item: (-self.documents(item[0]), len(item[1]), item[0][0]),
        ):
            masses = {self.mass(o) for o in e}
            if len(masses) == 1:
                yield masses.pop(), p, e, self.documents(e)

    def pooled(self, question: list[Label], path: Path) -> int:
        """Count Masses with independent witnesses for each requested clue."""
        answers = self.masses()
        for i in path:
            a = question[i]
            answers &= self[(a, a)].masses()
        return len(answers) if path else 0

    def matched(self, clues: list[Label]) -> dict[Origin, set[int]]:
        """Collect matches separately at each eligible occurrence."""
        return {
            o: {d for d, w in clues if self.holds(o, (d, w))} for o in self.evidence
        }

    def mode(self, scores: dict[Origin, int]) -> int:
        """Prefer the most frequent best match. Corpus order breaks a tie."""
        best = max(scores.values())
        return Counter(
            self.mass(o) for o in self.evidence if scores[o] == best
        ).most_common(1)[0][0]

    def answer(self, qid: int, clues: list[Label]) -> Reply:
        """Replicate the blind panel by literal cell descent on a tiny corpus."""
        matches = self.matched(clues)
        nonempty = [m for m in matches.values() if m]
        paths = self.states(clues)
        near = self.mode({o: adjacent(m) for o, m in matches.items()})
        many = self.mode({o: len(m) for o, m in matches.items()})
        r = Reply(
            qid,
            len(clues),
            len(nonempty),
            len({frozenset(m) for m in nonempty}),
            len(paths),
            max(map(len, paths.values()), default=0),
            0,
            near,
            many,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            {},
        )
        for w, p, _, docs in self.unanimous(paths):
            r.loose = r.loose or w
            if docs >= 2:
                r.pure += 1
                r.decisive[w] = min(r.decisive.get(w, len(p)), len(p))
                if len(p) <= 2 and not r.one:
                    r.one = w
                if len(p) <= 4 and not r.two:
                    r.two = w
                if not r.full:
                    r.full = w
                    r.docs = docs
                    r.path = sum(1 << i for i in p)
                    r.pooled = self.pooled(clues, p)
        return r


def adjacent(offsets: set[int]) -> int:
    """Count consecutive matches outward from each side of zero."""
    n = 0
    for step in (-1, 1):
        d = step
        while d in offsets:
            n += 1
            d += step
    return n


def ladder(depth: int) -> tuple[Matrix, list[Label]]:
    """Construct a case where every one of 2d supplied clues is necessary."""
    if depth <= 0:
        raise ValueError("Positive depth required")
    labels = [(i, -i) for i in range(1, 2 * depth + 1)]
    good = [1, *(-i for i, _ in labels)]
    rows: Corpus = [(0, good), (1, good)]
    for i, _ in labels:
        bad = good.copy()
        bad[0] = 2
        bad[i] = -len(good)
        rows.append((i + 1, bad))
    return Matrix.top(rows), labels
