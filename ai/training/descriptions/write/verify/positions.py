"""Reconstruct all transfers from possible intervals with a shared boundary pair."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator

type Words = tuple[int, ...]


class Source(NamedTuple):
    """Record one occurrence of the anchor Collection in each long row."""

    page: int
    visible: int
    previous: int
    width: int
    extra: int

    def rank(self) -> tuple[int, ...]:
        """Prefer longer matches and more additional agreements."""
        return (-self.width, -self.extra, self.page, self.visible, self.previous)


def score(visible: Words, old: Words, i: int, j: int, k: int) -> int:
    """Count agreement at equal signed offsets beyond the matched Collection."""
    if visible[i : i + k] != old[j : j + k] or len(visible) < i + k or len(old) < j + k:
        raise ValueError("Unmatched site")
    offsets = (*range(-16, 0), *range(k, k + 16))
    common = sum(
        visible[i + s] == old[j + s]
        for s in offsets
        if 0 <= i + s < len(visible) and 0 <= j + s < len(old)
    )
    return common + (i == j) + (len(visible) - i == len(old) - j)


class Move(NamedTuple):
    """Exchange Y for X at position d of the short description."""

    x: int
    y: int
    d: int
    w: int
    v: int
    left: int
    right: int

    def rank(self) -> tuple[int, ...]:
        """Favor the longest agreement across both sides."""
        return (
            -(self.left + self.right),
            -min(self.left, self.right),
            self.w + self.v,
            self.w,
            self.d,
            self.y,
            self.x,
        )


def match(a: Words, b: Words) -> int:
    """Measure a common initial run, including a shared end if present."""
    return next(
        (k for k, (x, y) in enumerate(zip(a, b, strict=False)) if x != y),
        min(len(a), len(b)) + (len(a) == len(b)),
    )


def contained(a: Words, part: Words) -> bool:
    """Test whole contiguous Collections."""
    return any(a[i : i + len(part)] == part for i in range(len(a)) if a[i] == part[0])


class Boundaries:
    """Index every short interval under the pair of positions framing it."""

    def __init__(self, visible: Words) -> None:
        """Represent Start and End by separate symbols."""
        self.a = visible
        self.occurrences: set[Words] = set()
        self.spans: dict[tuple[int, int], list[tuple[int, Words]]] = defaultdict(list)
        line = (-1, *visible, -2)
        for x in range(len(visible)):
            for stop in range(x + 1, min(x + 5, len(visible)) + 1):
                words = visible[x:stop]
                self.occurrences.add(words)
                self.spans[(line[x], line[stop + 1])].append((x, words))

    def intervals(self, original: Words, description: Words) -> Iterator[Move]:
        """Match old repeated Collections to newly observed intervals."""
        positions: dict[int, list[int]] = defaultdict(list)
        for d, word in enumerate(description):
            positions[word].append(d)
        prior = (-1, *original, -2)
        for y, word in enumerate(original):
            if word not in positions:
                continue
            for stop in range(y + 1, min(y + 5, len(original)) + 1):
                old = original[y:stop]
                if old in self.occurrences:
                    continue
                anchors = (prior[y], prior[stop + 1])
                if anchors not in self.spans:
                    continue
                for d in positions[word]:
                    if old != description[d : d + len(old)]:
                        continue
                    for x, new in self.spans[anchors]:
                        if (
                            old[0] == new[0]
                            or old[-1] == new[-1]
                            or contained(original, new)
                        ):
                            continue
                        left = match(self.a[:x][::-1], original[:y][::-1])
                        right = match(self.a[x + len(new) :], original[stop:])
                        yield Move(x, y, d, len(new), len(old), left, right)


def choose(options: list[Move], mode: str = "repeated") -> list[Move]:
    """Accept disjoint positions in priority order, in three separate rows."""
    used: list[set[int]] = [set() for _ in range(3)]
    active = []
    minimum = {"less": 2, "more": 6}.get(mode, 4)
    for step in options:
        if step.left + step.right < minimum:
            break
        if mode == "equal" and step.v != step.w:
            continue
        if mode == "both" and min(step.left, step.right) == 1:
            continue
        spans = (
            range(step.x, step.x + step.w),
            range(step.y, step.y + step.v),
            range(step.d, step.d + step.v),
        )
        if all(seen.isdisjoint(span) for seen, span in zip(used, spans, strict=True)):
            active.append(step)
            if mode == "first":
                break
            for seen, span in zip(used, spans, strict=True):
                seen.update(span)
    return sorted(active, key=lambda s: s.d)


def transplant(
    visible: Words, description: Words, steps: list[Move], *, shift: bool = False
) -> Words:
    """Work right to left so all replacements can use their original coordinates."""
    words = list(description)
    for s in reversed(steps):
        x = s.x
        if shift:
            x = x + 1 if x + s.w < len(visible) else max(0, x - 1)
        words[s.d : s.d + s.v] = visible[x : x + s.w]
    return tuple(words)


class Proposal:
    """Derive a moved description from a single pair of observations."""

    def __init__(
        self, source: Source, visible: Boundaries, original: Words, description: Words
    ) -> None:
        """Try the complete exchange in both directions and record each control."""
        self.source = source
        all_steps = sorted(visible.intervals(original, description), key=Move.rank)
        self.steps = choose(all_steps)
        self.raw = description
        self.new = transplant(visible.a, description, self.steps)
        self.reversible = True
        if self.steps:
            again = sorted(
                Boundaries(original).intervals(visible.a, self.new), key=Move.rank
            )
            self.reversible = (
                transplant(original, self.new, choose(again)) == description
            )
        self.answers = {
            "shared": description,
            "repeated": self.new,
            "reciprocal": self.new if self.reversible else description,
            "shift": transplant(visible.a, description, self.steps, shift=True),
        }
        for mode in ("less", "more", "both", "equal", "first"):
            self.answers[mode] = (
                transplant(visible.a, description, choose(all_steps, mode))
                if all_steps
                else description
            )

    def trace(self) -> Words:
        """Preserve every retained position for comparison with the writer."""
        return (
            *self.source,
            int(self.reversible),
            len(self.steps),
            *(part for step in self.steps for part in step),
        )
