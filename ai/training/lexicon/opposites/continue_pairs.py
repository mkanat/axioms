"""Find a one-place extension of the learned intervals and a literal two-token control."""

from __future__ import annotations

import os
from collections import Counter
from struct import Struct
from typing import NamedTuple

from ai.training.bridges.tables import PG
from ai.training.lexicon.opposites.exclude import events
from ai.training.lexicon.opposites.screen import OUT

type Key = tuple[int, int]


class Pattern(NamedTuple):
    """An opening, with the token before X and the entire following interval retained."""

    q: int
    gap: int
    before: tuple[int, ...]
    after: tuple[int, ...]


def patterns() -> list[Pattern]:
    """Restore every position of the retained alignments."""
    out = []
    with (OUT / "channels").open() as f:
        for line in f:
            i, g, n, _, *p = map(int, line.split())
            out.append(Pattern(2 * i + 1, 2 * g, tuple(p[:n]), tuple(p[n:])))
    return out


class Count(NamedTuple):
    """One literal mode with all of its repetition information."""

    token: int
    count: int
    ties: int
    total: int

    def majority(self) -> bool:
        """Use a strict majority, including every kind of possible next position."""
        return 2 * self.count > self.total


def counts() -> dict[Key, Count]:
    """Keep the first token in a modal tie as a direct reference."""
    result = {}
    with (OUT / "modes").open() as f:
        for line in f:
            q, x, y, n, _, k, total, *_ = map(int, line.split())
            result[(q, x)] = Count(y, n, k, total)
    return result


def extensions(rules: list[Pattern], modes: dict[Key, Count]) -> dict[int, Pattern]:
    """Require one longer interval and majority occurrence at the shorter origin."""
    result = {}
    for a in rules:
        mode = modes[(a.q, 0)]
        for b in rules:
            if (
                a.before == b.before
                and mode.majority()
                and b.after == (*a.after, mode.token)
            ):
                if modes[(b.q, 0)].total != mode.count or a.q in result:
                    raise ValueError("Wrong extension")
                result[a.q] = b
    return result


def totals(
    required: dict[Key, Count], widths: dict[int, int]
) -> dict[Key, Counter[int]]:
    """Count the next token after each literal winner, preserving first occurrence."""
    tallies: dict[Key, Counter[int]] = {k: Counter() for k in required}
    one = Struct("=I")
    with (PG / "index/text").open("rb") as f:
        for _, i, x, g, r, y in events():
            gap = 2 * g
            if gap not in widths:
                continue
            for k in ((gap, 0), (gap, x), (2 * r + 1, x)):
                vote = required.get(k)
                if vote and vote.token == y:
                    following = 0
                    if y:
                        at = (i + widths[gap] + 2) * one.size
                        following = one.unpack(os.pread(f.fileno(), one.size, at))[0]
                    tallies[k][following] += 1
    return tallies


def second(links: dict[int, Pattern], modes: dict[Key, Count]) -> dict[Key, int]:
    """Retrieve a second token or End from the same witnesses as the first."""
    rules = patterns()
    widths = {a.gap: len(a.after) for a in rules if a.q in links}
    # All openings with licensed extensions in the learned inventory have no parent.
    for a in rules:
        if a.q in links and any(
            b.gap == a.gap
            and len(b.before) < len(a.before)
            and a.before[-len(b.before) :] == b.before
            for b in rules
        ):
            raise ValueError("Unexpected parent")
    required = {
        k: v for k, v in modes.items() if k[0] in widths or (k[0] in links and k[1])
    }
    after = totals(required, widths)
    for key, value in required.items():
        if after[key].total() != value.count:
            raise ValueError("Incomplete follow-up")
    return {key: c.most_common(1)[0][0] for key, c in after.items()}


if __name__ == "__main__":
    votes = counts()
    extra = extensions(patterns(), votes)
    for earlier, later in extra.items():
        print(earlier, later, votes[(earlier, 0)])
    with (OUT / "second").open("w") as dest:
        for (q, x), y in sorted(second(extra, votes).items()):
            print(q, x, y, file=dest)
