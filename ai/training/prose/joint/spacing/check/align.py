"""Independent fixed-side search over all possible positions for the one change."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple, Protocol

from ai.training.prose.joint.gap.check.replay import (
    LIMIT,
    LONGEST,
    Evidence,
    Site,
    decide,
    minimum,
)

if TYPE_CHECKING:
    from collections import Counter
    from collections.abc import Iterator, Sequence

    from ai.training.prose.joint.gap.check.replay import Decision, Words

# Number of free Masses in the visible and training sequences respectively.
SHAPES = ((1, 1), (1, 0), (0, 1))
LABELS = ("replace", "prompt", "source", "shift", "pooled")
type Group = tuple[Site, ...]


class Archive(Evidence, Protocol):
    """Physical positions of uninterrupted training Collections."""

    @property
    def text(self) -> Sequence[int]:
        """Give access to the paragraph words including zero boundaries."""
        ...

    def hits(self, key: Words) -> Sequence[int]:
        """Return all physical addresses of the final Mass of this Collection."""
        ...


class Result(NamedTuple):
    """An admission decision and all deduplicated maximal placements."""

    minimum: int
    visits: int
    groups: tuple[Group, ...]

    def choices(self, archive: Evidence) -> tuple[Decision, ...]:
        """Take whole and successive column votes in physical order."""
        return tuple(decide(archive, list(group)) for group in self.groups)


def cutoff(source: Evidence, prompt: Words, w: int) -> tuple[int, int]:
    """Test every disjoint pair of short intervals at each candidate minimum."""
    if w:
        for k in range(w + 1, min(len(prompt), LONGEST) + 1):
            cost = minimum(source.anchors(prompt[-k:]))
            if cost <= LIMIT:
                return k, cost
    return 0, 0


def project(
    source: Archive, words: Words, tail: int
) -> Iterator[tuple[Sequence[int], int]]:
    """Use every possible triple in a fixed side, or that side if shorter."""
    n = min(3, len(words))
    for i in range(n, len(words) + 1):
        yield source.hits(words[i - n : i]), tail + len(words) - i


def placements(
    source: Archive, prompt: Words, k: int, right: int, shape: tuple[int, int]
) -> Iterator[Site]:
    """Test the exact two flanks required for this right width and this shape."""
    h, t = shape
    if len(prompt) < k + h:
        return
    left = prompt[-k - h : -right - h]
    suffix = prompt[-right:]
    candidates = [*project(source, left, right + t), *project(source, suffix, 0)]
    hits, delta = min(candidates, key=lambda candidate: len(candidate[0]))
    if len(hits) > LIMIT:
        raise ValueError("No affordable projection survives this placement")
    text = source.text
    for address in hits:
        p = address + delta
        begin = p + 1 - k - t
        if begin < 2 or p + 1 >= len(text):
            continue
        if t and (not text[p - right] or (h and text[p - right] == prompt[-right - 1])):
            continue
        if (
            tuple(text[begin : begin + len(left)]) != left
            or tuple(text[p + 1 - right : p + 1]) != suffix
        ):
            continue
        equal = k
        while equal + h < len(prompt) and prompt[-equal - h - 1] == text[p - equal - t]:
            equal += 1
        yield Site(p, equal + 1, right + 1)


def longest(items: Sequence[Site]) -> Group:
    """Retain all physically distinct maxima, resolving equal runs by largest Q."""
    length = max((a.length for a in items), default=0)
    chosen: dict[int, Site] = {}
    for item in items:
        if item.length == length and (
            item.p not in chosen or item.distance > chosen[item.p].distance
        ):
            chosen[item.p] = item
    return tuple(sorted(chosen.values()))


def search(source: Archive, prompt: Words, w: int, stats: Counter[str]) -> Result:
    """Enumerate all right widths independently of the writer's anchor pair."""
    k, cost = cutoff(source, prompt, w)
    groups = []
    for shape in SHAPES:
        observed = (
            [
                site
                for right in range(1, w + 1)
                for site in placements(source, prompt, k, right, shape)
            ]
            if k
            else []
        )
        winners = longest(observed)
        stats["alternative_splits"] += sum(
            s.length == winners[0].length for s in observed
        ) - len(winners)
        for site in winners:
            p, r = site.p, site.distance - 1
            if source.text[p - r] == prompt[-r - 1]:
                raise ValueError("Largest right width is shorter than the exact match")
        groups.append(winners)
    for merge in ((*groups[1], *groups[2]), (*groups[0], *groups[1], *groups[2])):
        winners = longest(merge)
        groups.append(winners)
        stats["merged_duplicates"] += sum(
            s.length == winners[0].length for s in merge
        ) - len(winners)
    return Result(k, cost, tuple(groups))


def strict(one: Decision, result: Decision, *, whole: bool) -> int:
    """Recompute the predeclared support, extra evidence and tie requirements."""
    bit = 1 if whole else 4
    if result.n == 0 or result.flags & bit:
        return 0
    votes = result.votes if whole else result.first_votes
    old = one.votes if whole else one.first_votes
    extra = result.length - 1 - one.length
    fragile = old <= 1 or bool(one.flags & bit)
    majority = votes >= 2 and 2 * votes > result.n
    if majority or extra >= 3 or (extra >= 2 and fragile):
        return result.whole if whole else result.column
    return 0
