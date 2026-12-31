"""Index learned exchanges at their first changed Mass."""

from __future__ import annotations

import sys
from collections import defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import number
from ai.training.linked.longer.collect import MAX_WIDTH
from ai.training.linked.longer.index import FORMS, indexed

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.linked.continuation.panel import Prompt
    from ai.training.linked.questions import Words


class Step(NamedTuple):
    """A witnessed change from one ordered Collection to another."""

    key: int
    support: Fraction
    count: int
    narrow: int


class Route(NamedTuple):
    """A proposed replacement, optionally via one other Collection."""

    x: int
    y: int
    q: Fraction
    c: int
    narrow: int
    between: int | None


def starts(t: Prompt) -> Iterator[Words]:
    """Collect the contiguous intervals that begin at the disagreement."""
    a, p = t
    i = len(p) - 1
    for j in range(i + 1, min(len(a), i + MAX_WIDTH) + 1):
        if not a[j - 1][0].isalpha():
            break
        yield a[i:j]


class Book:
    """Keep all repeated paths and only the single observations we will query."""

    def __init__(self, prompts: Iterable[Prompt]) -> None:
        """Read all observations and retain those needed for the visible prompts."""
        wanted: dict[Words, set[str]] = defaultdict(set)
        for prompt in prompts:
            for part in starts(prompt):
                wanted[part].add(prompt.prefix[-1])
        self.requested: dict[Words, int] = {}
        self.forms: list[Words] = []
        self.counts: list[int] = []
        needs: dict[int, set[str]] = {}
        with FORMS.open(encoding="utf-8") as data:
            for i, line in enumerate(data):
                s, n = line.split("\t")
                form = tuple(map(sys.intern, s.split()))
                self.forms.append(form)
                self.counts.append(int(n))
                if form in wanted:
                    self.requested[form] = i
                    needs[i] = wanted[form]
        self.all: dict[int, list[Step]] = defaultdict(list)
        self.after: dict[tuple[int, str], list[Step]] = defaultdict(list)
        for x, y, n, k in indexed():
            left = x in needs and self.forms[y][0] in needs[x]
            right = y in needs and self.forms[x][0] in needs[y]
            if n < 2 and not (left or right):
                continue
            share = Fraction(n, self.counts[x] + self.counts[y] - n)
            if n >= 2 or left:
                self.add(x, Step(y, share, n, k))
            if n >= 2 or right:
                self.add(y, Step(x, share, n, k))
        self.mapping = self.permute()
        self.reversed = self.returning(needs)

    def returning(self, needs: dict[int, set[str]]) -> set[tuple[int, int]]:
        """Find unique reverse winners given the proposed form and initial Mass."""
        probes = {
            (r.key, self.forms[x][0])
            for x, initials in needs.items()
            for w in initials
            for r in self.after.get((x, w), ())
        }
        best: dict[tuple[int, str], tuple[int, int]] = {}
        choice: dict[tuple[int, str], int] = {}
        for a, b, n, _ in indexed():
            for x, y in ((a, b), (b, a)):
                k = (y, self.forms[x][0])
                if k not in probes:
                    continue
                # With y fixed, fewer uses of x break count ties by coverage.
                score = (n, -self.counts[x])
                if k not in best or score > best[k]:
                    best[k], choice[k] = score, x
                elif score == best[k]:
                    choice.pop(k, None)
        return {(x, y) for (y, _), x in choice.items()}

    def add(self, x: int, r: Step) -> None:
        """Use the next supplied token to restrict the set to be read."""
        self.after[(x, self.forms[r.key][0])].append(r)
        if r.count >= 2:
            self.all[x].append(r)

    def permute(self, seed: int = 0) -> dict[int, int]:
        """Move the second origin among forms with similar width, use and options."""
        groups: dict[tuple[int, int, int], list[int]] = defaultdict(list)
        for i, steps in self.all.items():
            key = (
                len(self.forms[i]),
                self.counts[i].bit_length(),
                len(steps).bit_length(),
            )
            groups[key].append(i)
        mapping = {}
        key_prefix = f"mix{seed} " if seed else "mix "
        for group in groups.values():
            group.sort(key=lambda i: number(key_prefix + str(i)))
            mapping.update(zip(group, group[1:] + group[:1], strict=True))
        return mapping

    def direct(self, t: Prompt) -> Iterator[Route]:
        """Use every shared position of the queried Collections."""
        for part in starts(t):
            if (i := self.requested.get(part)) is None:
                continue
            for step in self.after.get((i, t.prefix[-1]), ()):
                yield Route(i, step.key, step.support, step.count, step.narrow, None)

    def span(self, t: Prompt, *, scramble: bool = False) -> Iterator[Route]:
        """Use repeated positions with another Collection as a second origin."""
        for part in starts(t):
            if (i := self.requested.get(part)) is None:
                continue
            for first in self.all.get(i, ()):
                a = first.key
                j = self.mapping[a] if scramble else a
                for second in self.after.get((j, t.prefix[-1]), ()):
                    k = second.key
                    if second.count < 2 or self.forms[k][-1] == part[-1]:
                        continue
                    yield Route(
                        i,
                        k,
                        min(first.support, second.support),
                        min(first.count, second.count),
                        min(first.narrow, second.narrow),
                        a,
                    )

    def ending(self, t: Prompt, r: Route) -> Words:
        """Carry the residue of the last Collection over into the unknown interval."""
        after = len(t.prefix) - 1 + len(self.forms[r.x])
        return self.forms[r.y][1:] + t.source[after:]
