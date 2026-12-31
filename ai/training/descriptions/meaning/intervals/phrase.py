"""Check an issued interval in the ordered words of an article paragraph."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.intervals.choose import Roles

if TYPE_CHECKING:
    from ai.training.descriptions.meaning.write.effects import Trace
    from ai.training.descriptions.meaning.write.score import Words


def starts(p: Words, a: Words) -> list[int]:
    """Find every occurrence before choosing the first one for completion."""
    return [i for i, w in enumerate(p) if w == a[0] and p[i : i + len(a)] == a]


class Phrase(NamedTuple):
    """A predicted ordered Collection with two ends and one interior."""

    left: Words
    gap: Words
    right: Words

    @property
    def full(self) -> Words:
        """The writer makes no claim about End after this Collection."""
        return (*self.left, *self.gap, *self.right)

    @classmethod
    def read(cls, row: Trace, variant: str = "issued") -> Phrase:
        """Hold order or the lexical change fixed while varying the other decision."""
        s = Roles.read(row)
        x = s.y if variant == "literal" else s.x
        k = (row["earlier"] if variant == "same_k" else row["k"],)
        g = () if variant == "closed" else tuple(row["gap"].split())
        if (s.dx > 0) != (variant == "reverse"):
            return cls(k, g, x)
        return cls(x, g, k)

    def score(self, p: Words) -> Counter[str]:
        """Measure paired endpoints, exact interior and first-occurrence completion."""
        result: Counter[str] = Counter()
        result["issued"] += 1
        left = starts(p, self.left)
        right = starts(p, self.right)
        result["left"] += bool(left)
        result["right"] += bool(right)
        result["both"] += bool(left and right)
        result["order"] += bool(
            left and right and left[0] + len(self.left) <= right[-1]
        )
        offered = [
            i + len(self.left)
            for i in left
            if i + len(self.left) + len(self.gap) in right
        ]
        result["distance"] += bool(offered)
        result["complete"] += any(p[i : i + len(self.gap)] == self.gap for i in offered)
        if left:
            start = left[0] + len(self.left)
            rest = (*self.gap, *self.right)
            result["first_next"] += p[start : start + 1] == rest[:1]
            result["first_gap"] += bool(
                self.gap and p[start : start + len(self.gap)] == self.gap
            )
            result["first_exact"] += p[start : start + len(rest)] == rest
        return result
