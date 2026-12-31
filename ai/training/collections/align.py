"""Count signed positions and align the columns between two visible symbols."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

type Row = tuple[str, ...]
type Pair = tuple[str, str]
type Profile = defaultdict[str, Counter[str]]

WIDTHS = range(4)


@dataclass(frozen=True)
class Frame:
    """Four visible Masses in sentence order. The gap lies between L and R."""

    x: str
    left: str
    right: str
    y: str

    @property
    def pair(self) -> Pair:
        """The two endpoints of the interval."""
        return self.left, self.right


def intersect[T](after: Counter[T], before: Counter[T]) -> dict[T, tuple[int, int]]:
    """Require both alignments. Compare the weaker witness count first."""
    return {
        word: (min(after[word], before[word]), max(after[word], before[word]))
        for word in after.keys() & before.keys()
    }


def leaders[T, S: (int, tuple[int, ...])](options: Mapping[T, S]) -> set[T]:
    """Return every strongest candidate, preserving ties."""
    if not options:
        return set()
    best = max(options.values())
    return {word for word, value in options.items() if value == best}


def nearest(counts: tuple[int, ...]) -> tuple[int, ...]:
    """Break ties on the shortest distance by moving outwards."""
    inside, left, right, outside = counts
    return inside, min(left, right), max(left, right), outside


class Mobility:
    """Store all cross-gap distances and both orientations for the inner slots."""

    def __init__(self, sentences: Iterable[Row], frames: set[Frame]) -> None:
        """Count every observed alphabetic pair at each queried displacement."""
        self.after: list[Profile] = [defaultdict(Counter) for _ in range(7)]
        self.before: list[Profile] = [defaultdict(Counter) for _ in WIDTHS]
        self.vocabulary: set[str] = set()
        self.together: set[Pair] = set()
        partners: defaultdict[str, set[str]] = defaultdict(set)
        for frame in frames:
            partners[frame.left].add(frame.right)
        for row in sentences:
            words = set(row)
            self.vocabulary.update(words)
            # Evaluation labels only. Check the entire sentence in either order.
            for left in words & partners.keys():
                self.together.update((left, r) for r in words & partners[left])
            for i, left in enumerate(row):
                if not left.isalpha():
                    continue
                for distance, right in enumerate(row[i + 1 : i + 7], start=1):
                    if not right.isalpha():
                        continue
                    # An inserted symbol can become the nearest new origin.
                    self.after[distance][left][right] += 1
                    if distance <= 3:
                        self.before[distance][right][left] += 1

    def counts(self, frame: Frame, width: int) -> tuple[int, ...]:
        """Count observations at each implied distance crossing the gap."""
        distance = width + 1
        return (
            self.after[distance][frame.left][frame.right],
            self.after[distance + 1][frame.x][frame.right],
            self.after[distance + 1][frame.left][frame.y],
            self.after[distance + 2][frame.x][frame.y],
        )

    def widths(self, frame: Frame) -> dict[str, set[int]]:
        """Infer the number of hidden words. Missing evidence ties all four."""
        direct = {k: self.counts(frame, k) for k in WIDTHS}
        reverse = Frame(frame.y, frame.right, frame.left, frame.x)
        return {
            "endpoints": leaders({k: v[0] for k, v in direct.items()}),
            "positions": leaders({k: sum(c > 0 for c in v) for k, v in direct.items()}),
            "counts": leaders({k: tuple(sorted(v)) for k, v in direct.items()}),
            "nearest": leaders({k: nearest(v) for k, v in direct.items()}),
            "reversed": leaders({k: nearest(self.counts(reverse, k)) for k in WIDTHS}),
        }

    def column(self, pair: Pair, width: int, slot: int) -> dict[str, tuple[int, int]]:
        """Find words seen at both distances, possibly in different rows."""
        left, right = pair
        return intersect(self.after[slot][left], self.before[width + 1 - slot][right])

    def move(
        self, pair: Pair, width: int, *, earlier: tuple[Row, Row] | None = None
    ) -> set[Row]:
        """Fill the stronger edge. Supply two empty rows to remember past origins."""
        if width == 0:
            return {()}
        left, right = pair
        past_left, past_right = earlier or ((), ())

        def edge(i: int) -> Mapping[str, tuple[int, ...]]:
            """Keep eligibility fixed and optionally compare counts from past origins."""
            choices = self.column(pair, width, i)
            if not past_left and not past_right:
                return choices
            scores: dict[str, tuple[int, ...]] = {}
            for word, counts in choices.items():
                values = list(counts)
                values.extend(
                    self.after[j][a][word] for j, a in enumerate(past_left, i + 1)
                )
                values.extend(
                    self.before[j][b][word]
                    for j, b in enumerate(past_right, width + 2 - i)
                )
                scores[word] = tuple(sorted(values))
            return scores

        first = edge(1)
        if width == 1:
            return {(w,) for w in leaders(first)}
        last = edge(width)
        best = max(
            max(first.values(), default=(0, 0)), max(last.values(), default=(0, 0))
        )
        result: set[Row] = set()
        for word, score in first.items():
            if score == best:
                history = (
                    ((left, *past_left), past_right) if earlier is not None else None
                )
                tails = self.move((word, right), width - 1, earlier=history)
                result.update((word, *rest) for rest in tails)
        for word, score in last.items():
            if score == best:
                history = (
                    (past_left, (right, *past_right)) if earlier is not None else None
                )
                heads = self.move((left, word), width - 1, earlier=history)
                result.update((*rest, word) for rest in heads)
        return result


class Intervals:
    """Preserve the joint occupants of adjacent columns in a training row."""

    def __init__(self, sentences: Iterable[Row], pairs: set[Pair], width: int) -> None:
        """Record one-sided and two-sided witnesses for nonempty intervals."""
        self.after: defaultdict[str, Counter[Row]] = defaultdict(Counter)
        self.before: defaultdict[str, Counter[Row]] = defaultdict(Counter)
        self.between: defaultdict[Pair, Counter[Row]] = defaultdict(Counter)
        self.all: Counter[Row] = Counter()
        lefts = {left for left, _ in pairs}
        rights = {right for _, right in pairs}
        for row in sentences:
            for i in range(len(row) - width + 1):
                left = row[i - 1] if i else ""
                right = row[i + width] if i + width < len(row) else ""
                words = row[i : i + width]
                if all(w.isalpha() for w in words):
                    self.all[words] += 1
                    if left in lefts:
                        self.after[left][words] += 1
                    if right in rights:
                        self.before[right][words] += 1
                    if (left, right) in pairs:
                        self.between[(left, right)][words] += 1

        self.common = leaders(self.all)

    def join(self, pair: Pair) -> dict[Row, tuple[int, int]]:
        """Insist on the same interior at both anchors, in the same order."""
        left, right = pair
        return intersect(self.after[left], self.before[right])
