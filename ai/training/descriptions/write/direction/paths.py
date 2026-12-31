"""Reconstruct a minimum sequence of witnesses for one completed answer."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from ai.training.descriptions.write.score import Words


class Run(NamedTuple):
    """Use a single contributor from first through the column before stop."""

    first: int
    stop: int
    contributor: int


class Trace(NamedTuple):
    """Keep the final decision at its own position after the last written Mass."""

    runs: tuple[Run, ...]
    least: int

    def closing(self) -> bool:
        """Identify a required change of source solely to stop writing."""
        final = self.runs[-1]
        return final.stop == final.first + 1

    def length(self) -> int:
        """Count the minimum number of runs supplying written words."""
        return len(self.runs) - int(self.closing())


def fewest(support: Iterable[tuple[int, ...]]) -> Trace:
    """Take a longest initial interval supplied by one donor and repeat."""
    start = 0
    options: tuple[int, ...] = ()
    path = []
    least = None
    n = 0
    for n, candidates in enumerate(support, 1):
        if not candidates:
            raise ValueError("No witness")
        least = min(least, len(candidates)) if least is not None else len(candidates)
        common = set(candidates).intersection(options)
        if common:
            options = tuple(r for r in options if r in common)
        else:
            if options:
                path.append(Run(start, n - 1, options[0]))
            start = n - 1
            options = candidates
    if not options or n < 2 or least is None:
        raise ValueError("Require at least one Mass followed by a boundary")
    path.append(Run(start, n, options[0]))
    return Trace(tuple(path), least)


def nominations(
    names: Mapping[int, Words], written: Words, *, joint: bool
) -> Iterable[tuple[int, ...]]:
    """Replay every vote, including closure, in the original order of contributors."""
    if joint:
        length = Counter(map(len, names.values())).most_common(1)[0][0]
        if length != len(written):
            raise ValueError("Independent columns changed length")
        names = {i: s for i, s in names.items() if len(s) == length}
    for k, expected in enumerate((*written, "")):
        choices = {
            i: s[k] if k < len(s) else ""
            for i, s in names.items()
            if k <= len(s) and (joint or not k or s[k - 1] == written[k - 1])
        }
        if not choices or Counter(choices.values()).most_common(1)[0][0] != expected:
            raise ValueError(("Disagree at column", k))
        yield tuple(i for i, vote in choices.items() if vote == expected)


def prove(names: Mapping[int, Words], written: Words, rule: str) -> Trace:
    """Require every unseen unmodified answer to change origin among its words."""
    if rule == "open_right_raw":
        names = {k: v[::-1] for k, v in names.items()}
        written = written[::-1]
    elif rule not in {"open_left_raw", "parallel_raw"}:
        raise ValueError(rule)
    result = fewest(nominations(names, written, joint=rule == "parallel_raw"))
    if result.length() < 2:
        raise ValueError("An unseen answer has a single source")
    return result
