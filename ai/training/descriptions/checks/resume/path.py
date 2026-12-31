"""Find the exact first disagreement when asking again after written words."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.descriptions.checks.exposure import Words
    from ai.training.descriptions.checks.ledger import Answer

WIDTHS = (1, 2, 3, 6)


class Stop(NamedTuple):
    """Keep a cut in original coordinates and the first observable outcome."""

    through: int
    reason: str
    calls: int = 1

    def exact(self) -> bool:
        """Require all remaining real words and the terminal End."""
        return self.reason == "exact"


def first(y: Words, k: int, answer: Answer) -> Stop:
    """Stop as soon as a decision differs, preserving every correct earlier word."""
    at = k
    for w in answer.words:
        if at == len(y):
            return Stop(at, "overlong")
        if w != y[at]:
            return Stop(at, "wrong")
        at += 1
    if answer.state == "end":
        return Stop(at, "exact" if at == len(y) else "early")
    if answer.state not in {"limit", "pass"}:
        raise ValueError("Unknown stopping state")
    return Stop(at, answer.state)


def direct(y: Words, answers: Sequence[Answer]) -> list[Stop]:
    """Inspect each request by itself, including the one after the final word."""
    if len(answers) != len(y) + 1:
        raise ValueError("Expected one question per cut")
    return [first(y, k, a) for k, a in enumerate(answers)]


def resume(stops: Sequence[Stop], width: int) -> list[Stop]:
    """Re-ask at the next boundary only when every accepted word matches."""
    if width < 1:
        raise ValueError("Use a positive interval")
    path = list(stops)
    for k in range(len(path) - 1, -1, -1):
        next_cut = k + width
        if path[k].through >= next_cut:
            future = path[next_cut]
            path[k] = Stop(future.through, future.reason, future.calls + 1)
    return path


def changes(
    answers: Sequence[Answer], stops: Sequence[Stop]
) -> Iterator[tuple[str, int, Answer, Answer]]:
    """Compare a remaining proposal to asking at a matching visible beginning."""
    for i, v in enumerate(stops):
        if v.through > i:
            a = answers[i]
            yield "after_one", i + 1, a._replace(words=a.words[1:]), answers[i + 1]
    for k in range(1, stops[0].through + 1):
        a = answers[0]
        yield "after_start", k, a._replace(words=a.words[k:]), answers[k]
