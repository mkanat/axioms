"""Apply the same positional comparisons in both orders and without direction."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.phrasing.ordering.search import GAP, sites

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.completion.index import Index
    from ai.training.phrasing.ordering.positions import Pair
    from ai.training.phrasing.ordering.search import Candidate, Focus, Site

type Rank = tuple[int, ...]


class Observation(NamedTuple):
    """Keep the two observed changes of origin and the surrounding alignments."""

    left: Site
    right: Site
    near: bool
    shared: int
    aligned: int

    def rank(self) -> Rank:
        """Prefer early placements, nearby titles and a preserved interval."""
        a, b = self.left, self.right
        return (
            int(self.near),
            a.first + b.first + a.clear + b.clear,
            self.shared,
            self.aligned,
            -a.position - b.position,
            -a.distance - b.distance,
        )


def alignment(source: Focus, candidate: Candidate) -> tuple[int, int]:
    """Align the openings by each shared cue's first positions."""
    a, b = source.words, candidate.words
    common = source.cues.intersection(b)
    best = 0
    for w in common:
        i, j = a.index(w), b.index(w)
        lower = max(-i, -j, -GAP)
        upper = min(len(a) - i, len(b) - j, GAP + 1)
        best = max(best, sum(a[i + d] == b[j + d] for d in range(lower, upper)))
    return len(common), best


def observe(
    table: Index, source: Focus, candidate: Candidate, anchors: Pair, *, near: bool
) -> Iterator[Observation]:
    """Resolve repeated occurrences without giving the comparison any preferred sign."""
    shared, aligned = alignment(source, candidate)
    first = list(sites(table, source.words, anchors))
    for second in sites(table, candidate.words, anchors):
        for left in first:
            if left.word == second.word:
                yield Observation(left, second, near, shared, aligned)


def choices(rows: list[Observation], anchors: Pair, *, old: bool) -> dict[str, Rank]:
    """Keep the candidate pool fixed for all but the original-pool comparison."""
    direct = []
    reverse = []
    same = []
    for row in rows:
        if row.left.anchor == row.right.anchor:
            same.append(row)
        elif row.left.anchor == anchors[0]:
            direct.append(row)
        else:
            reverse.append(row)
    signed = max((r.rank() for r in direct), default=())
    reflected = max((r.rank() for r in reverse), default=())
    return {
        "ordered": signed,
        "reflected": reflected,
        "either": max(signed, reflected),
        "unchanged": max((r.rank() for r in same), default=()),
        "no_order": max((r.rank() for r in rows), default=()),
        "no_near": max((r._replace(near=False).rank() for r in direct), default=()),
        "adjacent": max(
            (r.rank() for r in direct if r.left.distance == r.right.distance == 1),
            default=(),
        ),
        "old": signed if old else (),
    }
