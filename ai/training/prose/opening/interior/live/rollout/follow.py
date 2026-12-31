"""Measure only exact trajectories, consulting the next cut after a complete match."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.opening.interior.live.rollout.step import (
    COMPARE,
    FIXED,
    MODES,
    take,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from ai.training.prose.opening.interior.live.rollout.batch import Answer
    from ai.training.prose.opening.ledger import Tokens

LIMIT = 24
POLICIES = {
    f"{rule}_{mode}": (rule, mode)
    for rule in (*COMPARE, *FIXED)
    for mode in (MODES if rule in COMPARE else ("1", "6"))
}


class Result(NamedTuple):
    """Exact consecutive positions, number of visits and further tied visits."""

    hits: int
    calls: int
    doubles: int


class Route:
    """Read the next ledger record only if all intervening positions matched."""

    def __init__(self, read: Callable[[int], Answer], i: int, expected: Tokens) -> None:
        """Use only the expected positions through the limit or earlier End."""
        if not expected or len(expected) > LIMIT or not all(expected[:-1]):
            raise ValueError("Bad reference")
        self.read = read
        self.i = i
        self.expected = expected
        self.saved: dict[int, Answer] = {}

    def at(self, j: int) -> Answer:
        """Reuse one answer across every comparison passing this exact cut."""
        if j >= len(self.expected):
            raise ValueError("Crossed End or the evaluation limit")
        if j not in self.saved:
            self.saved[j] = self.read(self.i + j)
        return self.saved[j]

    def follow(self, rule: str, mode: str) -> Result:
        """Stop after a wrong word, abstention or terminal marker."""
        i = calls = again = 0
        while i < len(self.expected):
            visit = self.at(i)
            calls += 1
            again += visit.double and i > 0
            x = visit.options[rule]
            if not x.words:
                break
            for word in x.words[: min(take(mode, x.k), len(self.expected) - i)]:
                if self.expected[i] != word:
                    return Result(i, calls, again)
                i += 1
        return Result(i, calls, again)

    def check_width(self, j: int) -> Answer:
        """Check the width and site bounds after an exact supported extension."""
        old = self.at(0)
        new = self.at(j)
        if old.width + j != new.width or not 1 <= new.sites <= old.sites:
            raise ValueError((self.i, j, "Incorrect width or occurrence count"))
        return new

    def all(self) -> dict[str, Result]:
        """Check the literal column invariant with every reached agreement."""
        trials = {k: self.follow(*v) for k, v in POLICIES.items()}
        c = trials["one_col_1"]
        if c.hits != trials["one_col_6"].hits:
            raise ValueError((self.i, "Column decisions diverged"))
        for j in range(1, min(c.hits + 1, len(self.expected))):
            new = self.check_width(j)
            # Each longer offer must overlap the preceding five positions.
            proposal = self.at(j - 1).options["one_col"].words[1:]
            if new.options["one_col"].words[: len(proposal)] != proposal:
                raise ValueError((self.i, j, "Column continuation changed"))
        return trials

    def reach(self, rule: str) -> int:
        """Count the exact real positions in the initial agreed prefix."""
        x = self.at(0).options[rule]
        j = 0
        for w in x.words[: x.k]:
            if not w or w != self.expected[j]:
                break
            j += 1
            self.check_width(j)
        return j
